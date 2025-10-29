import pytest

from camera_service.config import AppConfig, CameraConfig, StreamConfig
from camera_service.pipeline import PipelineBuilder


def test_pipeline_includes_configured_dimensions() -> None:
    camera = CameraConfig(
        width=1920,
        height=1080,
        framerate=60,
        pixel_format="video/x-raw,format=YUY2",
    )
    config = AppConfig(
        camera=camera,
        stream=StreamConfig(encoder="x264enc", bitrate=4000),
    )
    pipeline = PipelineBuilder(config.camera, config.stream).build()
    assert "width=1920" in pipeline
    assert "height=1080" in pipeline
    assert "framerate=60/1" in pipeline
    assert "bitrate=4000" in pipeline
    assert "x264enc" in pipeline
    assert "video/x-raw,format=I420" in pipeline


def test_pipeline_falls_back_when_encoder_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    config = AppConfig(
        camera=CameraConfig(pixel_format="video/x-raw,format=YUY2"),
        stream=StreamConfig(encoder="custom_missing"),
    )
    call_log = []

    def fake_has_element(name: str) -> bool:
        call_log.append(name)
        return name == "x264enc"

    monkeypatch.setattr("camera_service.pipeline._has_element", fake_has_element)
    pipeline = PipelineBuilder(config.camera, config.stream).build()
    assert "x264enc" in pipeline
    assert call_log[0] == "custom_missing"


def test_pipeline_with_audio_branch() -> None:
    config = AppConfig(
        camera=CameraConfig(),
        stream=StreamConfig(encoder="x264enc", enable_audio=True),
    )
    pipeline = PipelineBuilder(config.camera, config.stream).build()
    assert "rtph264pay name=pay0" in pipeline
    assert "rtpmp4apay pt=97 name=pay1" in pipeline
    assert "jpegdec" in pipeline


def test_pipeline_auto_selects_available_encoder(monkeypatch: pytest.MonkeyPatch) -> None:
    config = AppConfig(
        camera=CameraConfig(pixel_format="video/x-raw,format=YUY2"),
        stream=StreamConfig(encoder="auto"),
    )

    def fake_has_element(name: str) -> bool:
        return name == "openh264enc"

    monkeypatch.setattr("camera_service.pipeline._has_element", fake_has_element)
    pipeline = PipelineBuilder(config.camera, config.stream).build()
    assert "openh264enc" in pipeline


def test_pipeline_inserts_decoder_for_jpeg_sources() -> None:
    pipeline = PipelineBuilder(CameraConfig(), StreamConfig()).build()
    assert "jpegdec" in pipeline
