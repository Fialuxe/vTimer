"""操作ウィンドウ。"""

import sys

import pyvirtualcam
from PySide6.QtCore import QEvent, QSettings, Qt, QTimer
from PySide6.QtGui import QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .render import HEIGHT, WIDTH, render, to_array
from .timer import Timer

FPS = 15
PREVIEW_WIDTH = 480

STYLE = """
QPushButton { padding: 10px 14px; font-size: 15px; }
QPushButton#start { font-size: 20px; font-weight: bold; padding: 14px; }
QPushButton#camera { font-weight: bold; }
QPushButton#camera:checked { background: #1f9d55; color: white; border-radius: 6px; }
"""


class MinutesBox(QSpinBox):
    """編集中でも、数値入力に不要なSpaceとRをウィンドウのショートカットに譲る。"""

    def event(self, event) -> bool:
        if event.type() == QEvent.Type.ShortcutOverride and event.key() in (
            Qt.Key.Key_Space,
            Qt.Key.Key_R,
        ):
            event.ignore()
            return False
        return super().event(event)


class MainWindow(QWidget):
    def __init__(self, settings: QSettings):
        super().__init__()
        self.setWindowTitle("vTimer")
        self.setStyleSheet(STYLE)
        self.settings = settings
        self.camera: pyvirtualcam.Camera | None = None

        self.preview = QLabel()
        self.preview.setFixedSize(PREVIEW_WIDTH, PREVIEW_WIDTH * HEIGHT // WIDTH)

        self.minutes = self._spin_box(1, 180, "minutes", 8)
        self.warning = self._spin_box(0, 60, "warning", 1)
        self.timer = Timer(self.minutes.value() * 60)
        self.minutes.valueChanged.connect(self._change_duration)

        self.mode = QComboBox()
        self.mode.addItem("カウントダウン（残り時間）", False)
        self.mode.addItem("カウントアップ（経過時間）", True)
        self.mode.setCurrentIndex(int(settings.value("count_up", False, type=bool)))
        # フォーカスを持つとSpaceで一覧が開いてしまう。
        self.mode.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.mode.currentIndexChanged.connect(
            lambda: settings.setValue("count_up", self.mode.currentData())
        )

        self.camera_button = QPushButton()
        self.camera_button.setObjectName("camera")
        self.camera_button.setCheckable(True)
        self.camera_button.clicked.connect(self._toggle_camera)

        self.start_button = QPushButton()
        self.start_button.setObjectName("start")
        self.start_button.clicked.connect(self._toggle_timer)
        self.reset_button = QPushButton("リセット（次の人へ）")
        self.reset_button.clicked.connect(self._reset)

        for key, action in (
            (Qt.Key.Key_Space, self._toggle_timer),
            (Qt.Key.Key_R, self._reset),
        ):
            shortcut = QShortcut(QKeySequence(key), self)
            shortcut.setAutoRepeat(False)
            shortcut.activated.connect(action)

        settings_row = QHBoxLayout()
        settings_row.addWidget(QLabel("発表時間"))
        settings_row.addWidget(self.minutes)
        settings_row.addStretch()
        settings_row.addWidget(QLabel("終了前のお知らせ"))
        settings_row.addWidget(self.warning)

        mode_row = QHBoxLayout()
        mode_row.addWidget(QLabel("表示"))
        mode_row.addWidget(self.mode, 1)

        controls = QHBoxLayout()
        controls.addWidget(self.start_button, 1)
        controls.addWidget(self.reset_button, 1)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addWidget(self.preview)
        layout.addLayout(mode_row)
        layout.addLayout(settings_row)
        layout.addWidget(self.camera_button)
        layout.addLayout(controls)
        layout.setSizeConstraint(QVBoxLayout.SizeConstraint.SetFixedSize)

        # 起動直後に数値欄が編集状態にならないようにする。
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.setFocus()

        self._update_labels()
        self._tick()
        self.ticker = QTimer(self)
        self.ticker.setTimerType(Qt.TimerType.PreciseTimer)
        self.ticker.timeout.connect(self._tick)
        self.ticker.start(1000 // FPS)

    def _spin_box(self, low: int, high: int, key: str, default: int) -> QSpinBox:
        box = MinutesBox()
        box.setRange(low, high)
        box.setSuffix(" 分")
        box.setValue(self.settings.value(key, default, type=int))
        box.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        box.valueChanged.connect(lambda value: self.settings.setValue(key, value))
        box.editingFinished.connect(box.clearFocus)
        return box

    def _change_duration(self, minutes: int) -> None:
        self.timer.duration = minutes * 60

    def _toggle_timer(self) -> None:
        if self.timer.running:
            self.timer.pause()
        else:
            self.timer.start()
        self._update_labels()

    def _reset(self) -> None:
        self.timer.reset()
        self._update_labels()

    def _toggle_camera(self) -> None:
        if self.camera is not None:
            self._close_camera()
        else:
            try:
                self.camera = pyvirtualcam.Camera(WIDTH, HEIGHT, FPS, backend="obs")
            except Exception as error:
                self._camera_failed(error)
        self._update_labels()

    def _close_camera(self) -> None:
        if self.camera is not None:
            self.camera.close()
            self.camera = None

    def _camera_failed(self, error: Exception) -> None:
        self._close_camera()
        self._update_labels()
        QMessageBox.warning(
            self,
            "仮想カメラを使えません",
            "次の点を確認してください。\n\n"
            "・OBS Studio がインストールされている\n"
            "・Macの場合、OBSで「仮想カメラ開始」を一度押し、"
            "システム設定でカメラ機能拡張を許可している\n"
            "・OBSなど、ほかのアプリが仮想カメラを使用中でない\n\n"
            f"詳細: {error}",
        )

    def _update_labels(self) -> None:
        on = self.camera is not None
        self.camera_button.setChecked(on)
        self.camera_button.setText("仮想カメラ ON（クリックで停止）" if on else "仮想カメラを ON にする")
        if self.timer.running:
            self.start_button.setText("一時停止")
        else:
            self.start_button.setText("再開" if self.timer.elapsed > 0 else "スタート")

    def _tick(self) -> None:
        image = render(self.timer, self.warning.value() * 60, self.mode.currentData())
        ratio = self.devicePixelRatioF()
        pixmap = QPixmap.fromImage(image).scaledToWidth(
            round(PREVIEW_WIDTH * ratio), Qt.TransformationMode.SmoothTransformation
        )
        pixmap.setDevicePixelRatio(ratio)
        self.preview.setPixmap(pixmap)
        if self.camera is not None:
            try:
                self.camera.send(to_array(image))
            except Exception as error:
                self._camera_failed(error)

    def closeEvent(self, event) -> None:
        self.ticker.stop()
        self._close_camera()
        super().closeEvent(event)


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow(QSettings("vTimer", "vTimer"))
    window.show()
    sys.exit(app.exec())
