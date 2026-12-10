from types import SimpleNamespace

import httpx
import pytest

from scripts import source_smoke


@pytest.mark.parametrize(
    ("status", "header", "expected_status", "expected"),
    [
        (429, " 30 ", "rate_limited", {"error_type": "rate_limited", "retry_after_seconds": 30}),
        (429, "0", "rate_limited", {"error_type": "rate_limited", "retry_after_seconds": 0}),
        (429, "3600", "rate_limited", {"error_type": "rate_limited", "retry_after_seconds": 3600}),
        (429, "3601", "rate_limited", {"error_type": "rate_limited"}),
        (429, None, "rate_limited", {"error_type": "rate_limited"}),
        (429, "Wed, 21 Oct 2015 07:28:00 GMT", "rate_limited", {"error_type": "rate_limited"}),
        (429, "0.5", "rate_limited", {"error_type": "rate_limited"}),
        (503, "30", "failed", {}),
    ],
)
@pytest.mark.asyncio
async def test_source_smoke_reports_rate_limit_without_retry(
    monkeypatch, status, header, expected_status, expected
):
    calls = 0

    async def probe():
        nonlocal calls
        calls += 1
        request = httpx.Request("GET", "https://example.invalid/")
        headers = {} if header is None else {"retry-after": header}
        httpx.Response(status, headers=headers, request=request).raise_for_status()

    async def no_sleep(_delay):
        pass

    sources = SimpleNamespace(sources={"gdelt": SimpleNamespace(enabled=True)})
    settings = SimpleNamespace(validate_yaml_configs=lambda: (None, sources, None))
    monkeypatch.setattr(source_smoke, "PROBES", {"gdelt": probe})
    monkeypatch.setattr(source_smoke, "get_settings", lambda: settings)
    monkeypatch.setattr(source_smoke.asyncio, "sleep", no_sleep)

    [result] = await source_smoke.run(include_searxng=False)

    assert calls == 1
    assert result.pop("duration_ms") >= 0
    assert result == {
        "source": "gdelt",
        "status": expected_status,
        "http_status": status,
        **expected,
    }


def test_source_smoke_exit_code_fails_only_on_genuine_failures():
    passed = [
        {"source": "gdelt", "status": "passed"},
        {"source": "searxng", "status": "requires_local_runtime"},
        {"source": "norsk-kilde", "status": "disabled"},
    ]
    assert source_smoke.report_exit_code(passed) == 0
    # 429 from a shared runner IP is reported and warned, not a failure.
    assert source_smoke.report_exit_code(
        passed + [{"source": "gdelt", "status": "rate_limited"}]
    ) == 0
    assert source_smoke.report_exit_code(
        passed + [{"source": "gdelt", "status": "failed"}]
    ) == 1
