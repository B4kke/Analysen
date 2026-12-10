import asyncio
import json
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest

from apps.api.app.domain.models import ResearchPassState, ResearchPassStatus
from apps.api.app.services.research_events import (
    END_EVENT,
    HEARTBEAT_EVENT,
    STATUS_EVENT,
    format_event,
    parse_cursor,
    research_event_stream,
)
from apps.api.app.services.research_heartbeat import heartbeat_key

NOW = datetime(2026, 11, 21, tzinfo=UTC)


class FakeRedis:
    def __init__(self, values: dict[str, bytes] | None = None, error: Exception | None = None):
        self.values = values or {}
        self.error = error
        self.read_keys: list[str] = []
        self.closed = False

    async def get(self, key: str) -> bytes | None:
        self.read_keys.append(key)
        if self.error is not None:
            raise self.error
        return self.values.get(key)

    async def aclose(self) -> None:
        self.closed = True


def sequence_loader(*states: ResearchPassState):
    remaining = list(states)

    async def load() -> ResearchPassState:
        if len(remaining) > 1:
            return remaining.pop(0)
        return remaining[0]

    return load


def frames(events: list[str]) -> list[dict[str, object]]:
    parsed: list[dict[str, object]] = []
    for chunk in events:
        frame: dict[str, object] = {}
        for line in chunk.strip().splitlines():
            field, _, value = line.partition(": ")
            if field == "data":
                frame["data"] = json.loads(value)
            else:
                frame[field] = value
        parsed.append(frame)
    return parsed


async def collect(stream: AsyncIterator[str]) -> list[str]:
    events: list[str] = []
    async with asyncio.timeout(5):
        async for event in stream:
            events.append(event)
    return events


def running_state(job_id: UUID) -> ResearchPassState:
    return ResearchPassState(status=ResearchPassStatus.RUNNING, job_id=job_id)


def test_format_event_is_single_line_json_with_optional_id():
    frame = format_event("heartbeat", {"tekst": "æøå", "linje": "a\nb"}, event_id="abc")
    assert frame.startswith("id: abc\nevent: heartbeat\ndata: ")
    assert frame.endswith("\n\n")
    payload = frame.split("data: ", 1)[1].strip()
    assert "\n" not in payload
    assert json.loads(payload) == {"tekst": "æøå", "linje": "a\nb"}


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, None),
        ("", None),
        ("bare-noe", None),
        ("ikke-en-uuid:stamp", None),
        (f"{uuid4()}:", None),
    ],
)
def test_parse_cursor_rejects_invalid_values(value, expected):
    assert parse_cursor(value) == expected


def test_parse_cursor_accepts_own_event_id():
    job = uuid4()
    assert parse_cursor(f"{job}:2026-11-21T00:00:00+00:00") == (
        job,
        "2026-11-21T00:00:00+00:00",
    )


@pytest.mark.asyncio
async def test_terminal_state_ends_without_reading_heartbeat():
    redis = FakeRedis()
    job = uuid4()
    events = await collect(
        research_event_stream(
            uuid4(),
            state_loader=sequence_loader(
                ResearchPassState(status=ResearchPassStatus.COMPLETED, job_id=job)
            ),
            client_factory=lambda: redis,
        )
    )
    parsed = frames(events)
    assert [frame["event"] for frame in parsed] == [STATUS_EVENT, END_EVENT]
    assert parsed[0]["data"]["status"] == "COMPLETED"
    assert redis.read_keys == []
    # No Redis client is created when the pass is already terminal.
    assert redis.closed is False


@pytest.mark.asyncio
async def test_stream_reports_fresh_heartbeat_then_stops_at_terminal_status():
    case, job = uuid4(), uuid4()
    redis = FakeRedis({heartbeat_key(case, job): NOW.isoformat().encode()})
    events = await collect(
        research_event_stream(
            case,
            state_loader=sequence_loader(
                running_state(job),
                ResearchPassState(status=ResearchPassStatus.COMPLETED, job_id=job),
            ),
            client_factory=lambda: redis,
            poll_seconds=0.005,
            status_check_seconds=0.01,
        )
    )
    parsed = frames(events)
    assert [frame["event"] for frame in parsed] == [
        STATUS_EVENT,
        HEARTBEAT_EVENT,
        STATUS_EVENT,
        END_EVENT,
    ]
    assert parsed[0]["data"]["status"] == "RUNNING"
    heartbeat = parsed[1]
    assert heartbeat["data"]["job_id"] == str(job)
    assert heartbeat["data"]["heartbeat_status"] in {"fresh", "stale"}
    assert str(heartbeat["id"]).startswith(str(job))
    assert parsed[2]["data"]["status"] == "COMPLETED"
    assert redis.closed is True


@pytest.mark.asyncio
async def test_stream_waits_through_queue_and_emits_running_heartbeat():
    case, job = uuid4(), uuid4()
    redis = FakeRedis({heartbeat_key(case, job): NOW.isoformat().encode()})
    events = await collect(
        research_event_stream(
            case,
            state_loader=sequence_loader(
                ResearchPassState(status=ResearchPassStatus.ENQUEUED, job_id=job),
                running_state(job),
                ResearchPassState(status=ResearchPassStatus.COMPLETED, job_id=job),
            ),
            client_factory=lambda: redis,
            poll_seconds=0.005,
            status_check_seconds=0.01,
        )
    )
    parsed = frames(events)
    assert [frame["data"]["status"] for frame in parsed if frame["event"] == STATUS_EVENT] == [
        "ENQUEUED",
        "RUNNING",
        "COMPLETED",
    ]
    heartbeat = next(frame for frame in parsed if frame["event"] == HEARTBEAT_EVENT)
    assert heartbeat["data"]["heartbeat_status"] in {"fresh", "stale"}
    assert parsed[0]["retry"] == "2500"


@pytest.mark.asyncio
async def test_job_change_ends_stream_without_mixing_jobs():
    case, first_job, second_job = uuid4(), uuid4(), uuid4()
    redis = FakeRedis({heartbeat_key(case, first_job): NOW.isoformat().encode()})
    events = await collect(
        research_event_stream(
            case,
            state_loader=sequence_loader(
                running_state(first_job),
                running_state(second_job),
            ),
            client_factory=lambda: redis,
            poll_seconds=0.005,
            status_check_seconds=0.01,
        )
    )
    parsed = frames(events)
    heartbeats = [frame["data"]["job_id"] for frame in parsed if frame["event"] == HEARTBEAT_EVENT]
    assert heartbeats == [str(first_job)]
    statuses = [frame["data"]["job_id"] for frame in parsed if frame["event"] == STATUS_EVENT]
    assert statuses == [str(first_job), str(second_job)]
    assert parsed[-1]["data"]["reason"] == "job_changed"


@pytest.mark.asyncio
async def test_missing_or_stale_heartbeat_never_terminalizes_the_pass():
    case, job = uuid4(), uuid4()
    redis = FakeRedis({heartbeat_key(case, job): (NOW - timedelta(minutes=5)).isoformat().encode()})
    events = await collect(
        research_event_stream(
            case,
            state_loader=sequence_loader(
                running_state(job),
                running_state(job),
                ResearchPassState(status=ResearchPassStatus.FAILED, job_id=job),
            ),
            client_factory=lambda: redis,
            poll_seconds=0.005,
            status_check_seconds=0.01,
        )
    )
    parsed = frames(events)
    statuses = [
        frame["data"]["status"] for frame in parsed if frame["event"] == STATUS_EVENT
    ]
    assert statuses == ["RUNNING", "FAILED"]
    heartbeat = next(frame for frame in parsed if frame["event"] == HEARTBEAT_EVENT)
    assert heartbeat["data"]["heartbeat_status"] == "stale"
    assert parsed[-1]["event"] == END_EVENT


@pytest.mark.asyncio
async def test_stream_is_isolated_to_the_current_case_and_job():
    case, job, other_job = uuid4(), uuid4(), uuid4()
    redis = FakeRedis({heartbeat_key(case, other_job): NOW.isoformat().encode()})
    events = await collect(
        research_event_stream(
            case,
            state_loader=sequence_loader(
                running_state(job),
                ResearchPassState(status=ResearchPassStatus.COMPLETED, job_id=job),
            ),
            client_factory=lambda: redis,
            poll_seconds=0.005,
            status_check_seconds=0.01,
        )
    )
    parsed = frames(events)
    heartbeat = next(frame for frame in parsed if frame["event"] == HEARTBEAT_EVENT)
    assert heartbeat["data"]["job_id"] == str(job)
    assert heartbeat["data"]["heartbeat_at"] is None
    assert heartbeat["data"]["heartbeat_status"] == "missing"
    emitted_jobs = {
        UUID(frame["data"]["job_id"])
        for frame in parsed
        if frame["event"] == HEARTBEAT_EVENT
    }
    assert other_job not in emitted_jobs
    assert all(key == heartbeat_key(case, job) for key in redis.read_keys)
    assert heartbeat_key(case, other_job) not in redis.read_keys


@pytest.mark.asyncio
async def test_reconnect_with_own_and_foreign_cursor_returns_current_snapshot():
    case, job, other_job = uuid4(), uuid4(), uuid4()
    redis = FakeRedis({heartbeat_key(case, job): NOW.isoformat().encode()})

    def stream(last_event_id: str | None):
        return research_event_stream(
            case,
            state_loader=sequence_loader(
                running_state(job),
                ResearchPassState(status=ResearchPassStatus.COMPLETED, job_id=job),
            ),
            client_factory=lambda: redis,
            last_event_id=last_event_id,
            poll_seconds=0.005,
            status_check_seconds=0.01,
        )

    first = frames(await collect(stream(None)))
    own_cursor = next(str(frame["id"]) for frame in first if "id" in frame)
    second = frames(await collect(stream(own_cursor)))
    foreign = frames(await collect(stream(f"{other_job}:2026-01-01T00:00:00+00:00")))

    assert second[0]["data"]["status"] == "RUNNING"
    assert foreign[0]["data"]["status"] == "RUNNING"
    assert [frame["event"] for frame in second] == [frame["event"] for frame in first]
    assert [frame["event"] for frame in foreign] == [frame["event"] for frame in first]
    assert all(
        frame["data"].get("job_id") in {None, str(job)}
        for frame in second + foreign
    )


@pytest.mark.asyncio
async def test_redis_failure_is_reported_as_unavailable_not_terminal():
    job = uuid4()
    redis = FakeRedis(error=OSError("redis unavailable"))
    events = await collect(
        research_event_stream(
            uuid4(),
            state_loader=sequence_loader(
                running_state(job),
                ResearchPassState(status=ResearchPassStatus.COMPLETED, job_id=job),
            ),
            client_factory=lambda: redis,
            poll_seconds=0.005,
            status_check_seconds=0.01,
        )
    )
    parsed = frames(events)
    heartbeat = next(frame for frame in parsed if frame["event"] == HEARTBEAT_EVENT)
    assert heartbeat["data"]["heartbeat_status"] == "unavailable"
    assert parsed[0]["data"]["status"] == "RUNNING"
    assert parsed[-1]["event"] == END_EVENT


@pytest.mark.asyncio
async def test_real_redis_heartbeat_is_streamed(monkeypatch):
    import os

    from redis.asyncio import Redis

    url = os.environ.get("TEST_REDIS_URL")
    if not url:
        pytest.skip("TEST_REDIS_URL is required")
    case, job = uuid4(), uuid4()
    observer = Redis.from_url(url, socket_timeout=2)
    key = heartbeat_key(case, job)
    try:
        await observer.set(key, datetime.now(UTC).isoformat(), ex=120)
        events = await collect(
            research_event_stream(
                case,
                state_loader=sequence_loader(
                    running_state(job),
                    ResearchPassState(status=ResearchPassStatus.COMPLETED, job_id=job),
                ),
                client_factory=lambda: Redis.from_url(url, socket_timeout=2),
                poll_seconds=0.01,
                status_check_seconds=0.02,
            )
        )
    finally:
        await observer.delete(key)
        await observer.aclose()

    parsed = frames(events)
    heartbeat = next(frame for frame in parsed if frame["event"] == HEARTBEAT_EVENT)
    assert heartbeat["data"]["job_id"] == str(job)
    assert heartbeat["data"]["heartbeat_status"] == "fresh"
    assert heartbeat["data"]["heartbeat_at"] is not None
    assert parsed[-1]["event"] == END_EVENT


def test_events_route_is_registered():
    from fastapi.testclient import TestClient

    from apps.api.app.main import app

    response = TestClient(app).get("/api/v1/investigations/not-a-uuid/events")
    assert response.status_code == 422
