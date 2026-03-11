import logging
import sys
from pathlib import Path
from typing import Callable, overload

from .handlers import TimestampedFileHandler
from .configs import LoggerConfig

def setup_logger(
        name: str,
        log_dir_path: Path | str,
        level: int = logging.INFO,
        max_file_size: int = 1024**2,
        max_dir_size: int = 1024**2 * 50,
        log_file_format: str | Callable[[], str] = "%Y-%m-%d__%H-%M-%S.log",
        echo: bool = False,
        log_fomat: str = "%(asctime)s | %(name)s | %(levelname)-8s | %(message)s"
    ) -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(log_fomat)

    file_handler = TimestampedFileHandler(
        log_dir_path,
        file_max_bytes=max_file_size,
        dir_max_bytes=max_dir_size,
        file_format=log_file_format,
        mode="a",
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    logger.setLevel(level)
    logger.addHandler(file_handler)

    if echo:
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
    
    return logger

def setup_logger_from_config(
        config: LoggerConfig,
    ) -> logging.Logger:
    logger = logging.getLogger(config.name)

    if logger.handlers:
        return logger
    if config.echo:
        config.handlers.append((logging.StreamHandler(sys.stdout), None))

    default_formatter = logging.Formatter(config.default_format)

    for handler, formatter in config.handlers:
        if formatter is None:
            formatter = default_formatter
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.setLevel(config.level)
    
    return logger
