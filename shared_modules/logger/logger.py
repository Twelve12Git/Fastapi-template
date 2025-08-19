import logging
import sys
from pathlib import Path
from typing import Literal
from datetime import datetime


class TimestampedFileHandler(logging.FileHandler):
        def __init__(self, base_path: Path, max_bytes: int, *args, **kwargs):
            assert Path(base_path).is_dir(), f"{base_path} is not a valid directory"
            self.base_path = base_path
            self.max_bytes = max_bytes
            self._set_new_filename()
            super().__init__(self.current_file, *args, **kwargs)

        def _set_new_filename(self):
            timestamp = datetime.now().strftime("%Y-%m-%d__%H-%M-%S")
            self.current_file = Path(self.base_path ,f"{timestamp}.log")

        def emit(self, record):
            try:
                if self.stream and self.stream.tell() >= self.max_bytes:
                    self.close()
                    self._set_new_filename()
                    self.baseFilename = str(self.current_file)
                    self.stream = self._open()
            except Exception:
                self.handleError(record)
            super().emit(record)

def setup_logger(
        name: str,
        level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        out_dir: str,
        echo: bool = False,
        log_fomat: str = "%(asctime)s | %(name)s | %(levelname)-8s | %(message)s"
    ) -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(log_fomat)

    file_handler = TimestampedFileHandler(
        out_dir,
        max_bytes=1024**2,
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
