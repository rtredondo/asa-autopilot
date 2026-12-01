"""Logging configuration for ASA Autopilot."""

import logging
import logging.handlers
import os
import tempfile
from pathlib import Path
from typing import Optional

# <project root>/logs, resolved from this file so it works on any machine
PROJECT_LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
FALLBACK_LOG_DIR = Path(tempfile.gettempdir()) / "asa-autopilot" / "logs"

_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


def _open_log_file(log_level: str) -> Optional[logging.Handler]:
    """Return a file handler in the first writable log dir, or None."""
    for log_dir in (PROJECT_LOG_DIR, FALLBACK_LOG_DIR):
        try:
            os.makedirs(log_dir, exist_ok=True)
            handler = logging.handlers.RotatingFileHandler(
                log_dir / "autopilot.log",
                maxBytes=10 * 1024 * 1024,  # 10 MB
                backupCount=5,
            )
        except OSError:  # includes PermissionError on read-only filesystems
            continue
        handler.setLevel(getattr(logging, log_level))
        handler.setFormatter(logging.Formatter(_FORMAT))
        return handler
    return None


def setup_logging(log_level: str = "INFO") -> None:
    """Configure logging for dry-run and production modes.

    Logs to the console always, and to <project>/logs/autopilot.log when
    writable (falling back to the system temp dir, then console only).

    Args:
        log_level: Logging level ('DEBUG', 'INFO', 'WARNING', 'ERROR').
    """
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level))

    # Guard against duplicate handlers (important for Streamlit reruns)
    if root_logger.handlers:
        return  # Handlers already configured, exit early

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))
    console_handler.setFormatter(logging.Formatter(_FORMAT))
    root_logger.addHandler(console_handler)

    # File handler (optional)
    file_handler = _open_log_file(log_level)
    if file_handler is not None:
        root_logger.addHandler(file_handler)
    else:
        root_logger.info("No writable log directory; logging to console only")
