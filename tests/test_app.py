import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QSettings, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from vtimer import app as app_module
from vtimer.app import MainWindow


class FakeCamera:
    def __init__(self, *args, **kwargs):
        self.frames, self.closed = [], False

    def send(self, frame):
        self.frames.append(frame)

    def close(self):
        self.closed = True


@pytest.fixture
def window(tmp_path):
    QApplication.instance() or QApplication([])
    settings = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    window = MainWindow(settings)
    window.show()
    QTest.qWait(50)
    yield window
    window.close()


@pytest.mark.parametrize("focus_settings", [False, True])
def test_shortcuts(window, focus_settings):
    window.activateWindow()
    if focus_settings:
        window.minutes.setFocus()
    for expected in (True, False, True):
        QTest.keyClick(window.focusWidget() or window, Qt.Key.Key_Space)
        assert window.timer.running is expected
    QTest.keyClick(window.focusWidget() or window, Qt.Key.Key_R)
    assert window.timer.elapsed == 0
    assert window.start_button.text() == "スタート"


def test_settings_are_saved(window):
    window.minutes.setValue(12)
    assert window.timer.duration == 720
    assert MainWindow(window.settings).minutes.value() == 12


def test_camera_on_send_off(window, monkeypatch):
    monkeypatch.setattr(app_module.pyvirtualcam, "Camera", FakeCamera)
    window.camera_button.click()
    camera = window.camera
    window._tick()
    assert camera.frames[-1].shape == (720, 1280, 3)
    window.camera_button.click()
    assert camera.closed and window.camera is None


def test_camera_failure_turns_off(window, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("no device")

    shown = []
    monkeypatch.setattr(app_module.pyvirtualcam, "Camera", fail)
    monkeypatch.setattr(app_module.QMessageBox, "warning", lambda *a: shown.append(a))
    window.camera_button.click()
    assert shown and window.camera is None and not window.camera_button.isChecked()


def test_count_up_can_be_switched_while_running(window):
    window.timer.start()
    before = window.timer.elapsed
    window.mode.setCurrentIndex(1)
    assert window.timer.running and window.timer.elapsed >= before
    window._tick()
    assert MainWindow(window.settings).mode.currentData() is True
    window.mode.setCurrentIndex(0)
    assert MainWindow(window.settings).mode.currentData() is False
