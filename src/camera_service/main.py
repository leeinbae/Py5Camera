"""CLI entry-point for the camera streaming service."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from .config import AppConfig, load_config
from .server import run


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="USB camera RTSP streaming service.")
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to YAML configuration file.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        help="Python logging level (default: INFO).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    config = load_config(args.config)
    run(config)


if __name__ == "__main__":
    main()
