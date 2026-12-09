"""Source-policy cache must reuse unchanged sources and reload runtime switches."""

import pytest
import yaml
from fastapi import HTTPException

from apps.api.app.api import source_policy
from apps.api.app.core.config import Settings


def _write_sources(path, *, enabled: bool) -> None:
    source = {"enabled": enabled, "access": "OPEN_NO_KEY"}
    if not enabled:
        source["reason"] = "test disabled"
    path.write_text(yaml.safe_dump({"sources": {"brreg_entities": source}}), encoding="utf-8")


def test_require_enabled_source_caches_unchanged_and_reloads_changes(monkeypatch, tmp_path):
    path = tmp_path / "sources.yaml"
    _write_sources(path, enabled=True)
    settings = Settings(_env_file=None)
    settings.source_config_path = path
    monkeypatch.setattr(source_policy, "get_settings", lambda: settings)
    source_policy._cached_sources.cache_clear()

    original_load_yaml = Settings.load_yaml
    calls: list[str] = []

    def counted_load_yaml(config_path):
        calls.append(str(config_path))
        return original_load_yaml(config_path)

    monkeypatch.setattr(Settings, "load_yaml", staticmethod(counted_load_yaml))

    source_policy.require_enabled_source("brreg_entities")
    source_policy.require_enabled_source("brreg_entities")
    assert len(calls) == 1

    _write_sources(path, enabled=False)
    with pytest.raises(HTTPException) as exc:
        source_policy.require_enabled_source("brreg_entities")
    assert exc.value.status_code == 503
    assert exc.value.detail == "Source disabled: brreg_entities"
    assert len(calls) == 2

    source_policy._cached_sources.cache_clear()
