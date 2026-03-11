import logging
import os
from pathlib import Path
from typing import Callable, overload
from datetime import datetime
import asyncio

from .configs import TimestampedFileHandlerConfig

class TimestampedFileHandler(logging.FileHandler):
        """A logging handler that creates log files with timestamps in their names and manages log file sizes and directory sizes."""
        @overload
        def __init__(self, base_path: Path, file_max_bytes: int, dir_max_bytes: int, file_format: str | Callable[[], str] = "%Y-%m-%d__%H-%M-%S.log", *args, **kwargs):
            ...

        @overload
        def __init__(self, config: TimestampedFileHandlerConfig, *args, **kwargs):
            ...

        def __init__(self, base_path_or_config, file_max_bytes: int = 1024**2, dir_max_bytes: int = 1024**2 * 50, file_format: str | Callable[[], str] = "%Y-%m-%d__%H-%M-%S.log", *args, **kwargs):
            if isinstance(base_path_or_config, TimestampedFileHandlerConfig):
                config = base_path_or_config
                base_path = config.base_path
                file_max_bytes = config.file_max_bytes
                dir_max_bytes = config.dir_max_bytes
                file_format = config.file_format
            else:
                base_path = base_path_or_config
                
            
            base_path = Path(base_path) if isinstance(base_path, str) else base_path
            try:
                os.makedirs(base_path, exist_ok=True)
            except:
                pass
            assert Path(base_path).is_dir(), f"{base_path} is not a valid directory."
            assert os.access(base_path, os.W_OK), f"{base_path} has not write permission."
            self.base_path = base_path
            self.file_format = file_format
            self.file_max_bytes = file_max_bytes
            self.dir_max_bytes = dir_max_bytes
            self.current_file: Path = self._filepath_fabric()
            super().__init__(self.current_file, *args, **kwargs)

        def _filepath_fabric(self) -> Path:
            if isinstance(self.file_format, str):
                file_name = datetime.now().strftime(self.file_format)
            else:
                file_name = self.file_format()
            return Path(self.base_path , file_name)

        async def _async_cleanup(self):
            total_size = 0
            files = []
            for f in await asyncio.to_thread(os.listdir, self.base_path):
                fp = self.base_path / f
                if await asyncio.to_thread(fp.is_file):
                    files.append(fp)
                    total_size += (await asyncio.to_thread(fp.stat)).st_size
            if not self.dir_max_bytes == -1 and total_size >= self.dir_max_bytes and files:
                oldest = min(files, key=lambda f: f.stat().st_mtime)
                await asyncio.to_thread(oldest.unlink)

        def _sync_cleanup(self):
            total_size = 0
            files = []
            for f in os.listdir(self.base_path):
                fp = self.base_path / f
                if fp.is_file():
                    files.append(fp)
                    total_size += fp.stat().st_size
            if not self.dir_max_bytes == -1 and total_size >= self.dir_max_bytes and files:
                oldest = min(files, key=lambda f: f.stat().st_mtime)
                oldest.unlink()

        def emit(self, record):
            try:
                if not self.file_max_bytes == -1 and self.stream and self.stream.tell() >= self.file_max_bytes: # file max size reached => start new log file
                    self.close()
                    self.current_file = self._filepath_fabric()
                    self.baseFilename = str(self.current_file)
                    self.stream = self._open()
                # dir max size reached => delete oldest log file
                if asyncio.get_running_loop() is not None:
                    asyncio.create_task(self._async_cleanup())
                else:
                    self._sync_cleanup()
            except Exception:
                self.handleError(record)
            super().emit(record)
