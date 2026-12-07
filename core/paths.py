"""资源路径解析：源码运行与 PyInstaller 打包后都能找到 assets/data。"""
from __future__ import annotations

import os
import sys


def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", None)
    if not base:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)
