"""Bounded SSE activity stream for the current research pass.

Only public checkpoint data leaves the server: pass status, job id and
heartbeat freshness. Model reasoning, prompts, evidence and personal data are
never part of an event. Closing the stream is not a completion signal;
terminal status is read from the stored audit state.
"""

import asyncio
import json
from collections.abc import AsyncIterator, Awaitable, Callable
from datetime import UTC, datetime
from uuid import UUID

import structlog
from redis.asyncio import Redis

from apps.api.app.core.config import get_settings
from apps.api.app.domain.models import ResearchPassState, ResearchPassStatus
from apps.api.app.services.research_heartbeat import heartbeat_freshness, heartbeat_key

StateLoader = Callable[[], Awaitable[ResearchPassState | None]]

POLL_SECONDS = 1.0
STATUS_CHECK_SECONDS = 2.0
REDIS_TIMEOUT_SECONDS = 2.0
RETRY_MILLISECONDS = 2500

HEARTBEAT_EVENT = "heartbeat"
STATUS_EVENT = "status"
END_EVENT = "end"
ACTIVE_STATUSES = frozenset(
    {
        ResearchPassStatus.REQUESTED,
        ResearchPassStatus.ENQUEUED,
        ResearchPassStatus.RUNNING,
    }
)


def _client() -> Redis:
    settings = get_settings()
    return Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=2,
        socket_timeout=2,
    )


def format_event(event: str, data: dict[str, object], *, event_id: str | None = None) -> str:
    """Render one SSE frame with a single-line JSON payload."""
    lines: list[str] = []
    if event_id is not None:
        lines.append(f"id: {event_id}")
    lines.append(f"event: {event}")
    lines.append(f"data: {json.dumps(data, ensure_ascii=False, separators=(',', ':'))}")
    return "\n".join(lines) + "\n\n"


def parse_cursor(value: str | None) -> tuple[UUID, str] | None:
    """Parse a Last-Event-ID written by this stream, rejecting anything else."""
    if not value:
        return None
    job, separator, stamp = value.partition(":")
    if not separator or not stamp:
        return None
    try:
        return UUID(job), stamp
    except ValueError:
        return None


def _status_payload(state: ResearchPassState) -> dict[str, object]:
    return {
        "job_id": str(state.job_id) if state.job_id else None,
        "status": state.status.value,
        "started_at": state.started_at.isoformat() if state.started_at else None,
        "completed_at": state.completed_at.isoformat() if state.completed_at else None,
        "error_code": state.error_code,
    }


def _heartbeat_payload(
    job_id: UUID, stamp: datetime | None, status: str
) -> dict[str, object]:
    return {
        "job_id": str(job_id),
        "heartbeat_at": stamp.isoformat() if stamp else None,
        "heartbeat_status": status,
    }


async def research_event_stream(
    investigation_id: UUID,
    *,
    state_loader: StateLoader,
    last_event_id: str | None = None,
    client_factory: Callable[[], Redis] = _client,
    poll_seconds: float = POLL_SECONDS,
    status_check_seconds: float = STATUS_CHECK_SECONDS,
) -> AsyncIterator[str]:
    """Stream the current job's status and heartbeat until it is terminal.

    Every (re)connection starts with the current stored status, never with
    replayed history, so a stale browser cursor cannot resurrect an old job.
    A cursor from another job is logged and otherwise ignored: events are keyed
    by this case's current job id only.
    """
    state = await state_loader()
    if state is None:
        yield format_event(END_EVENT, {"reason": "investigation_unavailable"})
        return
    yield f"retry: {RETRY_MILLISECONDS}\n" + format_event(
        STATUS_EVENT,
        _status_payload(state),
        event_id=f"{state.job_id}:status:{state.status.value}" if state.job_id else None,
    )
    if state.status not in ACTIVE_STATUSES or state.job_id is None:
        yield format_event(END_EVENT, {"reason": "terminal"})
        return

    job_id = state.job_id
    cursor = parse_cursor(last_event_id)
    structlog.get_logger().debug(
        "research_event_stream_open",
        investigation_id=str(investigation_id),
        job_id=str(job_id),
        resume=bool(cursor and cursor[0] == job_id),
        foreign_cursor=bool(cursor and cursor[0] != job_id),
    )

    client = client_factory()
    last_emitted: tuple[str | None, str] | None = None
    last_status = state.status
    elapsed = 0.0
    try:
        while True:
            # The key is job-scoped and only the worker writes it, so a value
            # found while status is still ENQUEUED is real worker activity, not
            # a guess. A missing value remains an uncertainty label.
            stamp: datetime | None
            freshness: str
            try:
                value = await asyncio.wait_for(
                    client.get(heartbeat_key(investigation_id, job_id)),
                    timeout=REDIS_TIMEOUT_SECONDS,
                )
                stamp, freshness = heartbeat_freshness(value, now=datetime.now(UTC))
            except Exception:
                stamp, freshness = None, "unavailable"
            current = (stamp.isoformat() if stamp else None, freshness)
            if current != last_emitted:
                last_emitted = current
                yield format_event(
                    HEARTBEAT_EVENT,
                    _heartbeat_payload(job_id, stamp, freshness),
                    event_id=f"{job_id}:{current[0]}" if current[0] else None,
                )
            await asyncio.sleep(poll_seconds)
            elapsed += poll_seconds
            if elapsed < status_check_seconds:
                continue
            elapsed = 0.0
            state = await state_loader()
            if state is None:
                yield format_event(END_EVENT, {"reason": "investigation_unavailable"})
                return
            if state.status != last_status or state.job_id != job_id:
                last_status = state.status
                last_emitted = None
                yield format_event(
                    STATUS_EVENT,
                    _status_payload(state),
                    event_id=f"{state.job_id}:status:{state.status.value}"
                    if state.job_id
                    else None,
                )
            if state.job_id != job_id:
                yield format_event(END_EVENT, {"reason": "job_changed"})
                return
            if state.status not in ACTIVE_STATUSES:
                yield format_event(END_EVENT, {"reason": "terminal"})
                return
    finally:
        await client.aclose()
