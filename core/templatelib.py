"""模板库加载与保存。"""
from __future__ import annotations

import json
import os
import sys

from .authors import AuthorStyle


def _base_dir() -> str:
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


DEFAULT_PATH = os.path.join(_base_dir(), "data", "templates.json")


class TemplateLibrary:
    def __init__(self, path: str | None = None):
        self.path = path or DEFAULT_PATH
        self.items: list[dict] = []
        self.load()

    def load(self) -> None:
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            self.items = data.get("templates", [])
        except Exception:
            self.items = []

    def save(self, path: str | None = None) -> str:
        p = path or self.path
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "templates": self.items}, f, ensure_ascii=False, indent=1)
        return p

    def groups(self) -> list[str]:
        out: list[str] = []
        for t in self.items:
            g = t.get("group", "其他")
            if g not in out:
                out.append(g)
        return out

    def by_group(self, group: str) -> list[dict]:
        return [t for t in self.items if t.get("group") == group]

    def get(self, tid: str) -> dict | None:
        for t in self.items:
            if t.get("id") == tid:
                return t
        return None

    def author_style(self, tid: str) -> AuthorStyle:
        t = self.get(tid)
        if not t:
            return AuthorStyle()
        return AuthorStyle.from_dict(t.get("author_style"))

    def add(self, item: dict) -> None:
        self.items = [t for t in self.items if t.get("id") != item.get("id")]
        self.items.append(item)

    def remove(self, tid: str) -> None:
        self.items = [t for t in self.items if t.get("id") != tid]
