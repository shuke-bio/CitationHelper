"""后台导入线程。"""
from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from core.pipeline import BuildOptions, build_paths


class ImportWorker(QThread):
    progress = Signal(int, int, str)      # done, total, filename
    one_done = Signal(object)             # Reference
    finished_all = Signal(list)           # list[Reference]

    def __init__(self, paths: list[str], options: BuildOptions, workers: int = 4):
        super().__init__()
        self.paths = paths
        self.options = options
        self.workers = workers
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self):
        try:
            refs = build_paths(
                self.paths, self.options,
                on_item=lambda r: self.one_done.emit(r),
                on_progress=lambda i, t, f: self.progress.emit(i, t, f),
                should_stop=lambda: self._stop,
                workers=self.workers,
            )
        except Exception:
            refs = []
        self.finished_all.emit(refs)
