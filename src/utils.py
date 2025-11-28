"""
Utility functions for MaixCAM Automation
"""

import time
import json
from pathlib import Path
from dataclasses import dataclass


def get_timestamp() -> str:
    """Get formatted timestamp string"""
    return time.strftime("%Y%m%d_%H%M%S")


def ensure_dir(path: str) -> Path:
    """Ensure directory exists and return Path object"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def load_json(path: str) -> dict:
    """Load JSON file safely"""
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_json(path: str, data: dict) -> bool:
    """Save data to JSON file"""
    try:
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception:
        return False


@dataclass
class Timer:
    """Simple timer utility"""
    
    _start: float = 0.0
    _elapsed: float = 0.0
    _running: bool = False
    
    def start(self) -> None:
        if not self._running:
            self._start = time.time()
            self._running = True
    
    def stop(self) -> float:
        if self._running:
            self._elapsed = time.time() - self._start
            self._running = False
        return self._elapsed
    
    def reset(self) -> None:
        self._start = 0.0
        self._elapsed = 0.0
        self._running = False
    
    @property
    def elapsed(self) -> float:
        if self._running:
            return time.time() - self._start
        return self._elapsed
    
    @property
    def elapsed_ms(self) -> float:
        return self.elapsed * 1000


class RateLimiter:
    """Rate limiter for actions"""
    
    def __init__(self, min_interval_ms: float):
        self._min_interval = min_interval_ms
        self._last_time: float = 0.0
    
    def can_proceed(self) -> bool:
        current = time.time() * 1000
        if current - self._last_time >= self._min_interval:
            self._last_time = current
            return True
        return False
    
    def reset(self) -> None:
        self._last_time = 0.0


class MovingAverage:
    """Calculate moving average"""
    
    def __init__(self, window_size: int = 10):
        self._window_size = window_size
        self._values: list[float] = []
    
    def add(self, value: float) -> float:
        self._values.append(value)
        if len(self._values) > self._window_size:
            self._values = self._values[-self._window_size:]
        return self.average
    
    @property
    def average(self) -> float:
        if not self._values:
            return 0.0
        return sum(self._values) / len(self._values)
    
    def reset(self) -> None:
        self._values.clear()
