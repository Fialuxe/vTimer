"""UIに依存しないタイマーのロジック。"""

import math
import time
from collections.abc import Callable


class Timer:
    """カウントダウンし、0を過ぎたら超過時間を数え続ける。"""

    def __init__(self, duration: float, clock: Callable[[], float] = time.monotonic):
        self.duration = duration
        self._clock = clock
        self._elapsed = 0.0
        self._started_at: float | None = None

    @property
    def running(self) -> bool:
        return self._started_at is not None

    @property
    def elapsed(self) -> float:
        if self._started_at is None:
            return self._elapsed
        return self._elapsed + self._clock() - self._started_at

    @property
    def remaining(self) -> float:
        """残り秒数。超過中は負になる。"""
        return self.duration - self.elapsed

    def start(self) -> None:
        if self._started_at is None:
            self._started_at = self._clock()

    def pause(self) -> None:
        self._elapsed = self.elapsed
        self._started_at = None

    def reset(self) -> None:
        self._elapsed = 0.0
        self._started_at = None


def format_remaining(remaining: float) -> str:
    """残り時間は切り上げ、超過時間は切り捨てて表示する。"""
    if remaining > 0:
        seconds, sign = math.ceil(remaining), ""
    else:
        seconds = math.floor(-remaining)
        sign = "+" if seconds else ""
    return f"{sign}{seconds // 60}:{seconds % 60:02d}"


def format_elapsed(elapsed: float) -> str:
    """経過時間は切り捨てて表示する。"""
    seconds = math.floor(elapsed)
    return f"{seconds // 60}:{seconds % 60:02d}"
