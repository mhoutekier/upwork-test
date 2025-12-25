"""Shared state for target name storage."""

from dataclasses import dataclass
from typing import Optional
import threading


@dataclass
class NameState:
    target_name: Optional[str] = None
    _lock: threading.Lock = None
    
    def __post_init__(self):
        self._lock = threading.Lock()
    
    def set_target_name(self, name: str):
        with self._lock:
            self.target_name = name
    
    def get_target_name(self) -> Optional[str]:
        with self._lock:
            return self.target_name
    
    def clear(self):
        with self._lock:
            self.target_name = None


_state = NameState()


def set_target_name(name: str):
    _state.set_target_name(name)


def get_target_name() -> Optional[str]:
    return _state.get_target_name()


def clear_target_name():
    _state.clear()
