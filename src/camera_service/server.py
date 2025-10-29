"""RTSP server setup for the camera streaming service."""

from __future__ import annotations

import logging

import gi

gi.require_version("Gst", "1.0")
gi.require_version("GstRtspServer", "1.0")
from gi.repository import GLib, Gst, GstRtspServer

from .config import AppConfig
from .pipeline import PipelineBuilder

LOGGER = logging.getLogger(__name__)


class CameraMediaFactory(GstRtspServer.RTSPMediaFactory):
    """RTSP media factory that exposes the configured camera pipeline."""

    def __init__(self, pipeline: str) -> None:
        super().__init__()
        self._pipeline = pipeline
        self.set_shared(True)

    def do_create_element(self, _url: GstRtspServer.RTSPUrl) -> Gst.Element:  # type: ignore[override]
        return Gst.parse_launch(self._pipeline)


def run(config: AppConfig) -> None:
    """Start the RTSP server with the supplied configuration."""
    Gst.init(None)
    pipeline = PipelineBuilder(config.camera, config.stream).build()
    LOGGER.info("Starting RTSP server with pipeline: %s", pipeline)

    factory = CameraMediaFactory(pipeline)
    server = GstRtspServer.RTSPServer.new()
    server.props.service = str(config.stream.port)

    mounts = server.get_mount_points()
    mount_path = f"/{config.stream.mountpoint}"
    mounts.add_factory(mount_path, factory)
    LOGGER.info("RTSP mount available at rtsp://<host>:%s%s", config.stream.port, mount_path)

    server.attach(None)

    loop = GLib.MainLoop()
    try:
        loop.run()
    except KeyboardInterrupt:
        LOGGER.info("Shutting down RTSP server")
        loop.quit()
