"""Configuration loading utilities for the camera streaming service."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

import yaml


@dataclass(frozen=True)
class CameraConfig:
    """Camera capture configuration."""

    device: str = "/dev/video0"
    width: int = 1280
    height: int = 720
    framerate: int = 30
    pixel_format: str = "image/jpeg"
    decoder: str = "jpegdec"


@dataclass(frozen=True)
class StreamConfig:
    """RTSP streaming configuration."""

    port: int = 8554
    mountpoint: str = "camera"
    encoder: str = "auto"
    bitrate: int = 2000
    enable_audio: bool = False


@dataclass(frozen=True)
class AppConfig:
    """Aggregated service configuration."""

    camera: CameraConfig = CameraConfig()
    stream: StreamConfig = StreamConfig()


def _merge_dataclass(default: Any, override: Mapping[str, Any]) -> Any:
    """Create a dataclass instance using overrides when provided."""
    kwargs = {}
    for field in default.__dataclass_fields__:  # type: ignore[attr-defined]
        if field in override:
            kwargs[field] = override[field]
        else:
            kwargs[field] = getattr(default, field)
    return type(default)(**kwargs)


def load_config(path: Path | None) -> AppConfig:
    """Load application configuration from YAML. Return defaults when missing."""
    if path is None:
        return AppConfig()

    data: dict[str, Any] = {}
    if path.exists():
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    camera_override = data.get("camera", {})
    stream_override = data.get("stream", {})

    return AppConfig(
        camera=_merge_dataclass(AppConfig().camera, camera_override),
        stream=_merge_dataclass(AppConfig().stream, stream_override),
    )
