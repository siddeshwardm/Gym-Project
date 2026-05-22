import logging
import os
import threading
from logging.handlers import RotatingFileHandler
from typing import List


# In-memory ring buffer for UI polling
_MAX_LINES = 500
_buffer_lock = threading.Lock()
_buffer: List[str] = []


class _BufferingHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
        except Exception:
            msg = str(record.getMessage())

        with _buffer_lock:
            global _buffer
            _buffer.append(msg)
            if len(_buffer) > _MAX_LINES:
                # keep only last _MAX_LINES
                _buffer = _buffer[-_MAX_LINES:]


def get_recent_logs(limit: int = 200) -> List[str]:
    """Return last `limit` lines from in-memory buffer."""
    if limit < 1:
        limit = 1

    with _buffer_lock:
        if not _buffer:
            return []
        return _buffer[-limit:]


def setup_logging(log_level: str = "INFO") -> None:
    """Configure app logger to write to:
    - rotating log file: logs/app.log
    - in-memory buffer for /logs UI

    Intentionally avoids stdout/stderr StreamHandler so logs don't spam VSCode output/webview.
    """

    level = getattr(logging, log_level.upper(), logging.INFO)

    # Ensure log directory exists
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .../app
    log_dir = os.path.join(base_dir, "..", "logs")
    log_dir = os.path.abspath(log_dir)
    os.makedirs(log_dir, exist_ok=True)

    log_file_path = os.path.join(log_dir, "app.log")

    logger = logging.getLogger("gym-app")
    logger.setLevel(level)
    logger.propagate = False  # prevent double logging to root/uvicorn handlers

    # Avoid duplicate handlers if setup_logging called multiple times
    if getattr(logger, "_gym_logging_configured", False):
        return

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    buffering_handler = _BufferingHandler()
    buffering_handler.setLevel(level)
    buffering_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        log_file_path,
        maxBytes=2 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    logger.addHandler(buffering_handler)
    logger.addHandler(file_handler)

    setattr(logger, "_gym_logging_configured", True)

