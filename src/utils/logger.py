"""Logging configuration using structlog and rich."""

import logging
import sys
from pathlib import Path
from datetime import datetime
from rich.logging import RichHandler
from rich.console import Console

console = Console()


def setup_logging(log_dir: Path, log_level: str = "INFO"):
    """
    Set up logging with both file and console output.

    Args:
        log_dir: Directory to store log files
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    log_dir.mkdir(parents=True, exist_ok=True)

    # Create log filename with timestamp
    log_file = log_dir / f"agent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            # File handler
            logging.FileHandler(log_file, encoding='utf-8'),
            # Rich console handler
            RichHandler(
                console=console,
                rich_tracebacks=True,
                markup=True,
                show_time=False,
                show_path=False
            )
        ]
    )

    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized. Log file: {log_file}")

    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(name)
