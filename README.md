# Camera Streaming Service

Python-based RTSP streaming service targeting Raspberry Pi 5 with a USB camera input. Streams are consumable by VLC or any RTSP-compatible player.

## Quick Start

```bash
poetry install
poetry run camera-service --config configs/profile.yaml
```

Open VLC on another machine and choose `Media > Open Network Stream`, then enter:

```
rtsp://<raspberrypi-host>:8554/camera
```

## Development

- `make install` – create/update the virtual environment.
- `make run` – start the RTSP server with the default configuration.
- `make lint` – run `ruff` and `black` checks.
- `make test` – execute the `pytest` suite.
