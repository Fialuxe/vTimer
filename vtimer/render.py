"""カメラとプレビューに共通のタイマー映像を描く。"""

import numpy as np
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QImage, QPainter

from .timer import Timer, format_elapsed, format_remaining

WIDTH, HEIGHT = 1280, 720

NORMAL = (QColor("#10151c"), QColor("#ffffff"), QColor("#4aa3ff"))
WARNING = (QColor("#ffc42e"), QColor("#1a1400"), QColor("#1a1400"))
OVER = (QColor("#c81e2b"), QColor("#ffffff"), QColor("#ffffff"))


def _fit_font(text: str, max_width: float, pixel_size: int) -> QFont:
    font = QFont()
    font.setBold(True)
    font.setPixelSize(pixel_size)
    width = QFontMetricsF(font).horizontalAdvance(text)
    if width > max_width:
        font.setPixelSize(int(pixel_size * max_width / width))
    return font


def render(timer: Timer, warning_seconds: float, count_up: bool = False) -> QImage:
    elapsed = timer.elapsed
    remaining = timer.duration - elapsed
    if remaining <= 0:
        background, foreground, accent = OVER
        status = "時間です"
    elif remaining <= warning_seconds:
        background, foreground, accent = WARNING
        status = "まもなく終了"
    else:
        background, foreground, accent = NORMAL
        status = "経過時間" if count_up else "残り時間"
    if not timer.running:
        status = "一時停止中" if elapsed > 0 else "開始前"

    image = QImage(WIDTH, HEIGHT, QImage.Format.Format_RGB888)
    image.fill(background)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(foreground)

    painter.setFont(_fit_font(status, WIDTH - 160, 72))
    painter.drawText(QRectF(0, 50, WIDTH, 110), Qt.AlignmentFlag.AlignCenter, status)

    text = format_elapsed(elapsed) if count_up else format_remaining(remaining)
    # 数字が変わるたびに文字サイズが揺れないよう、同じ桁数の "0" で幅を測る。
    template = "".join("0" if c.isdigit() else c for c in text)
    painter.setFont(_fit_font(template, WIDTH - 120, 430))
    painter.drawText(QRectF(0, 150, WIDTH, 430), Qt.AlignmentFlag.AlignCenter, text)

    bar = QRectF(80, 620, WIDTH - 160, 28)
    painter.setPen(Qt.PenStyle.NoPen)
    track = QColor(accent)
    track.setAlpha(60)
    painter.setBrush(track)
    painter.drawRoundedRect(bar, 14, 14)
    ratio = min(max((elapsed if count_up else remaining) / timer.duration, 0.0), 1.0)
    if ratio > 0:
        painter.setClipRect(QRectF(bar.x(), bar.y(), bar.width() * ratio, bar.height()))
        painter.setBrush(accent)
        painter.drawRoundedRect(bar, 14, 14)
    painter.end()
    return image


def to_array(image: QImage) -> np.ndarray:
    """RGB888のQImageを、カメラに渡す (高さ, 幅, 3) の配列にする。"""
    data = np.frombuffer(image.constBits(), np.uint8)
    rows = data.reshape(image.height(), image.bytesPerLine())
    return rows[:, : image.width() * 3].reshape(image.height(), image.width(), 3).copy()
