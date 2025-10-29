"""Helpers for building GStreamer pipelines for the RTSP service."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Iterable

import gi

gi.require_version("Gst", "1.0")
from gi.repository import Gst

from .config import CameraConfig, StreamConfig

LOGGER = logging.getLogger(__name__)

_AUTO_ENCODER_ORDER = (
    "v4l2h264enc",
    "v4l2codech264enc",
    "nvh264enc",
    "vah264lpenc",
    "vah264enc",
    "openh264enc",
    "x264enc",
)


def _has_element(name: str) -> bool:
    """Return True if the named element is registered."""
    Gst.init(None)
    return Gst.ElementFactory.find(name) is not None


def _first_available(candidates: Iterable[str]) -> str | None:
    for name in candidates:
        if _has_element(name):
            return name
    return None


@dataclass(frozen=True)
class PipelineBuilder:
    """Compose a GStreamer pipeline string for the RTSP media factory."""

    camera: CameraConfig
    stream: StreamConfig

    def build(self) -> str:
        """Return a pipeline string suitable for Gst.parse_launch."""
        caps = self._source_caps()
        elements: list[str] = [
            f"v4l2src device={self.camera.device}",
            caps,
        ]

        if self.camera.pixel_format.startswith("image/"):
            decoder = self.camera.decoder or "jpegdec"
            if not _has_element(decoder):
                raise ValueError(
                    f"Decoder '{decoder}' required for pixel format {self.camera.pixel_format} "
                    "is not available."
                )
            elements.append(decoder)

        elements.extend(
            [
                "videoconvert",
                "video/x-raw,format=I420",
                "queue leaky=2 max-size-buffers=30",
                self._encoder_stage(),
                "rtph264pay name=pay0 pt=96 config-interval=1",
            ]
        )

        video_branch = " ! ".join(elements)

        if not self.stream.enable_audio:
            return video_branch

        audio_branch = (
            "alsasrc device=hw:1 ! audio/x-raw,rate=44100,channels=2 "
            "! queue leaky=2 max-size-time=2000000000 "
            "! voaacenc bitrate=128000 "
            "! rtpmp4apay pt=97 name=pay1"
        )
        return f"( {video_branch} ) ( {audio_branch} )"

    def _encoder_stage(self) -> str:
        """Return the encoder pipeline stage based on configuration."""
        encoder_name = self.stream.encoder
        candidates: tuple[str, ...]

        if encoder_name == "auto":
            selected = _first_available(_AUTO_ENCODER_ORDER)
            if selected is None:
                raise ValueError(
                    "No supported H.264 encoder found. Install a GStreamer H.264 encoder plugin "
                    "or set stream.encoder to a custom element."
                )
            LOGGER.info("Auto-selected encoder: %s", selected)
            return self._encoder_pipeline(selected)

        if not _has_element(encoder_name):
            LOGGER.warning(
                "Configured encoder '%s' is unavailable. Falling back to software encoders.",
                encoder_name,
            )
            candidates = ("x264enc", "openh264enc")
            selected = _first_available(candidates)
            if selected is None:
                raise ValueError(
                    f"Encoder '{encoder_name}' not available and no fallback encoders present."
                )
            LOGGER.info("Selected fallback encoder: %s", selected)
            return self._encoder_pipeline(selected)

        return self._encoder_pipeline(encoder_name)

    def _encoder_pipeline(self, name: str) -> str:
        """Map a GStreamer encoder element to a pipeline string."""
        if name == "x264enc":
            return (
                "x264enc tune=zerolatency speed-preset=ultrafast bitrate="
                f"{self.stream.bitrate} key-int-max=30"
            )
        if name in {"v4l2h264enc", "v4l2codech264enc"}:
            return (
                f"{name} extra-controls=\"controls,h264_profile=1\" "
                f"bitrate={self.stream.bitrate}"
            )
        if name in {"nvh264enc", "vah264lpenc", "vah264enc"}:
            return f"{name} bitrate={self.stream.bitrate * 1000}"
        if name == "openh264enc":
            bitrate_bps = self.stream.bitrate * 1000
            return (
                f"openh264enc bitrate={bitrate_bps} enable-frame-skip=true "
                "gop-size=30 complexity=low"
            )
        # Allow custom encoder strings directly
        return name

    def _source_caps(self) -> str:
        """Return the capture caps string."""
        base = (
            f"{self.camera.pixel_format},width={self.camera.width},height={self.camera.height},"
            f"framerate={self.camera.framerate}/1"
        )
        if self.camera.pixel_format.startswith("video/"):
            return base
        return base
