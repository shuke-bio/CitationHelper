"""生成应用图标：蓝色圆角底 + 白色粗体「引」字。

「引」= 文献引用。用黑体粗笔，小尺寸下也能认出字形；
各尺寸单独绘制，不靠缩放，保证 16px 也尽量清楚。
"""
import os
import struct
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtCore import QBuffer, QIODevice, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QFont, QFontDatabase, QImage,
                           QLinearGradient, QPainter, QPainterPath)
from PySide6.QtWidgets import QApplication

APP = QApplication([])

SIZES = [16, 24, 32, 48, 64, 128, 256]

# 黑体笔画均匀、结构清楚，优先用；退而求其次用雅黑粗体
FAMILY = "Microsoft YaHei"
for _f in (r"C:\Windows\Fonts\simhei.ttf",
           r"C:\Windows\Fonts\msyhbd.ttc",
           r"C:\Windows\Fonts\msyh.ttc"):
    if os.path.exists(_f):
        _id = QFontDatabase.addApplicationFont(_f)
        _fams = QFontDatabase.applicationFontFamilies(_id)
        if _fams:
            FAMILY = _fams[0]
            break
print("字体：", FAMILY)


def draw(size: int) -> QImage:
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setRenderHint(QPainter.TextAntialiasing, True)
    s = size / 256.0

    grad = QLinearGradient(0, 0, size, size)
    grad.setColorAt(0.0, QColor("#3D74FF"))
    grad.setColorAt(1.0, QColor("#1E5AF0"))
    path = QPainterPath()
    path.addRoundedRect(QRectF(6 * s, 6 * s, 244 * s, 244 * s), 56 * s, 56 * s)
    p.fillPath(path, QBrush(grad))

    # 字形尽量撑满：小图标留白更少，保证可辨
    ratio = 0.74 if size >= 48 else 0.82
    font = QFont(FAMILY, -1, QFont.Bold)
    font.setBold(True)
    font.setPixelSize(int(round(size * ratio)))
    p.setFont(font)
    p.setPen(QColor("#FFFFFF"))
    rect = QRectF(0, 0, size, size)
    # 字高居中略偏上，视觉重心更稳
    rect.moveTop(-int(size * 0.02))
    p.drawText(rect, Qt.AlignCenter | Qt.TextSingleLine, "引")
    # 极轻重复描边，等于再加粗一点，小尺寸下不至于糊成灰块
    if size <= 48:
        rect2 = QRectF(rect)
        rect2.moveLeft(rect2.left() + 0.6)
        p.drawText(rect2, Qt.AlignCenter | Qt.TextSingleLine, "引")

    p.end()
    return img


def png_bytes(img: QImage) -> bytes:
    buf = QBuffer()
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return bytes(buf.data())


def save_ico(path: str, items: list[tuple[int, QImage]]):
    blobs = [png_bytes(img) for _, img in items]
    header = struct.pack("<HHH", 0, 1, len(items))
    offset = 6 + 16 * len(items)
    entries = b""
    for (size, _), data in zip(items, blobs):
        w = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", w, w, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    with open(path, "wb") as f:
        f.write(header + entries + b"".join(blobs))


def main():
    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
    os.makedirs(out_dir, exist_ok=True)

    for s in SIZES:
        draw(s).save(os.path.join(out_dir, f"app_{s}.png"), "PNG")
    draw(256).save(os.path.join(out_dir, "app.png"), "PNG")
    save_ico(os.path.join(out_dir, "app.ico"), [(s, draw(s)) for s in SIZES])

    print("app.png:", os.path.getsize(os.path.join(out_dir, "app.png")), "字节")
    print("app.ico:", os.path.getsize(os.path.join(out_dir, "app.ico")), "字节（7 个尺寸）")


if __name__ == "__main__":
    main()
