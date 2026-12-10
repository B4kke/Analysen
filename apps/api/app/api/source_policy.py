"""Source switches shared by direct HTTP API paths."""

from functools import lru_cache
from pathlib import Path

from fastapi import HTTPException

from apps.api.app.core.config import Settings, get_settings
from apps.api.app.core.config_models import SourcesConfig
from apps.api.app.services.source_router import named_source_enabled


@lru_cache(maxsize=32)
def _cached_sources(config_path: str, mtime_ns: int, size: int) -> SourcesConfig:
    """Cache unchanged source files; reload automatically when stat identity changes."""
    del mtime_ns, size  # Cache keys; contents are read only on a key miss.
    return SourcesConfig.model_validate(Settings.load_yaml(Path(config_path)))


def _sources() -> SourcesConfig:
    settings = get_settings()
    path = settings.source_config_path
    stat = path.stat()
    return _cached_sources(str(path.resolve()), stat.st_mtime_ns, stat.st_size)


def require_enabled_source(source_id: str) -> None:
    if not named_source_enabled(source_id, _sources()):
        raise HTTPException(status_code=503, detail=f"Source disabled: {source_id}")
