# Repository Guidelines

## Project Structure & Module Organization
Keep application code inside `src/`, grouped by responsibility: `src/capture/` for camera interfaces, `src/stream/` for pipeline orchestration, and `src/api/` for control endpoints. Configuration files belong in `configs/`, reusable scripts in `scripts/`, and integration environments (Docker, systemd units) in `deploy/`. Store test suites in `tests/` mirroring module names. Assets such as diagrams or sample playlists belong in `docs/`.

## Build, Test, and Development Commands
Run `poetry install` to create the virtual environment with streaming dependencies (`opencv-python`, `aiortc`, `ffmpeg-python`). Use `make run` to launch the local streaming service, binding the USB camera to a GStreamer pipeline and exposing an RTSP endpoint consumable by VLC (`rtsp://<host>:8554/camera`). Execute `make lint` before every PR; it wraps `ruff` and `black`. Use `make test` for the full `pytest` suite with coverage.

## Coding Style & Naming Conventions
Write Python 3.11 code with 4-space indentation. Prefer composition over inheritance for pipeline nodes, and keep functions under 40 lines. Name modules and packages with lowercase underscores (`camera_control.py`), classes in PascalCase, and async coroutines with an `_async` suffix when paired with sync counterparts. All files must pass `ruff check` and `black --line-length 100`. Document public functions with concise docstrings describing stream inputs/outputs.

## Testing Guidelines
Use `pytest` for unit and integration tests; place fixtures under `tests/conftest.py`. Name test files `test_<module>.py` and individual tests `test_<condition>_<expected>()`. Target ≥85% line coverage, with must-cover areas including frame acquisition, RTP session negotiation, and error handling for device loss. For camera-dependent tests, mark them with `@pytest.mark.hardware` and gate them behind `PYTEST_ADDOPTS="--hardware"` to keep CI deterministic.

## Commit & Pull Request Guidelines
Follow Conventional Commits (`feat:`, `fix:`, `chore:`). Reference tickets in the footer (`Refs: CAM-123`). Limit commits to a single logical change and ensure each builds and passes tests. Pull requests need a summary of behavior, VLC validation steps (e.g., `cvlc rtsp://...`), screenshots or logs of successful playback, and linked issue numbers. Mention required follow-up tasks in the PR description instead of TODO comments.

## Streaming & Deployment Notes
Confirm the USB camera is mapped to `/dev/video0` before running services. External clients should whitelist UDP ports 5000-5005 for RTP. For multi-host testing, export `STREAM_HOST=<public-ip>` so discovery scripts advertise an address reachable by VLC peers. Document any codec or resolution changes in `configs/profile.yaml`.
