import logging
from collections import deque
from logging.handlers import RotatingFileHandler
from typing import Deque, List, Optional


# In-memory ring buffer for log lines (for the /logs page)
_LOG_BUFFER_MAX = 500
_log_buffer: Deque[str] = deque(maxlen=_LOG_BUFFER_MAX)


class BufferingHandler(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            _log_buffer.append(msg)
        except Exception:
            # Never break the app due to logging issues
            pass


def get_recent_logs(limit: int = 200) -> List[str]:
    limit = max(1, int(limit))
    if limit >= len(_log_buffer):
        return list(_log_buffer)
    return list(_log_buffer)[-limit:]


def setup_logging(
    *,
    log_level: str = "INFO",
    log_file: str = "logs/app.log",
    max_bytes: int = 2_000_000,
    backup_count: int = 5,
) -> None:
    # Root logger config
    root_logger = logging.getLogger()

    # Avoid double-setup in case of reloads
    if getattr(root_logger, "_gym_logging_configured", False):
        return
    root_logger._gym_logging_configured = True  # type: ignore[attr-defined]

    level = getattr(logging, log_level.upper(), logging.INFO)
    root_logger.setLevel(level)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    # In-memory handler
    buffer_handler = BufferingHandler()
    buffer_handler.setLevel(level)
    buffer_handler.setFormatter(formatter)

    # Important: do not add StreamHandler (no stdout prints)
    root_logger.handlers.clear()
    root_logger.addHandler(file_handler)
    root_logger.addHandler(buffer_handler)


def get_app_logger(name: Optional[str] = None) -> logging.Logger:
    return logging.getLogger(name if name else "gym-app")

