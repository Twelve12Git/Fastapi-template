from dataclasses import dataclass, field
import logging
from pathlib import Path
from typing import Callable

@dataclass
class LoggerConfig:
    name: str
    level: int | str = field(default=logging.INFO)
    echo: bool = field(default=False)
    default_format: str = field(default="%(asctime)s | %(name)s | %(levelname)-8s | %(message)s")
    
    handlers: list[tuple[logging.Handler, logging.Formatter | None]] = field(default_factory=list)

    def __post_init__(self):
        if isinstance(self.level, str):
            if self.level not in logging._nameToLevel:
                raise ValueError(f"Invalid logging level: {self.level}. Must be one of {list(logging._nameToLevel.keys())}")
        elif isinstance(self.level, int):
            if self.level < 0:
                raise ValueError(f"Logging level must be non-negative: {self.level}")
        else:
            raise TypeError(f"Level must be int or str, got {type(self.level)}")



@dataclass
class TimestampedFileHandlerConfig:
    base_path: Path
    file_max_bytes: int = field(default=1024**2)
    dir_max_bytes: int = field(default=1024**2 * 50)
    file_format: str | Callable[[], str] = field(default="%Y-%m-%d__%H-%M-%S.log")
