import pytest

from vtimer.timer import Timer, format_elapsed, format_remaining


class Clock:
    now = 100.0

    def __call__(self):
        return self.now


def test_pause_resume_and_reset():
    clock = Clock()
    timer = Timer(480, clock)
    timer.start()
    clock.now += 10
    timer.start()  # 二重スタートで時間が戻らない
    timer.pause()
    clock.now += 100
    assert timer.remaining == 470
    timer.start()
    clock.now += 480
    assert timer.remaining == -10
    timer.reset()
    assert timer.remaining == 480 and not timer.running


@pytest.mark.parametrize(
    "remaining, text",
    [(480, "8:00"), (479.5, "8:00"), (0.1, "0:01"), (0, "0:00"),
     (-0.5, "0:00"), (-1, "+0:01"), (-75, "+1:15"), (6000, "100:00")],
)
def test_format(remaining, text):
    assert format_remaining(remaining) == text


@pytest.mark.parametrize(
    "elapsed, text", [(0, "0:00"), (0.9, "0:00"), (1, "0:01"), (480, "8:00"), (555, "9:15")]
)
def test_format_elapsed(elapsed, text):
    assert format_elapsed(elapsed) == text
