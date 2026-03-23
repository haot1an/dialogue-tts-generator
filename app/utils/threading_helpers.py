"""
Helpers for running asyncio coroutines in a background thread
and safely posting results back to the tkinter main thread.
"""

import asyncio
import threading
from typing import Callable, Optional


class WorkerThread(threading.Thread):
    """
    Runs an async coroutine in a dedicated thread.

    Usage:
        t = WorkerThread(coro_factory=lambda: my_coro(...),
                         on_progress=..., on_done=..., root=root)
        t.start()
        # to cancel:
        t.stop()
    """

    def __init__(
        self,
        coro_factory: Callable,   # callable that returns a coroutine
        on_done: Callable,        # called with the coroutine's return value
        root,                     # tkinter/CTk root for root.after()
        on_log: Optional[Callable] = None,
    ):
        super().__init__(daemon=True)
        self._coro_factory = coro_factory
        self._on_done = on_done
        self._root = root
        self._on_log = on_log
        self.stop_event = threading.Event()

    def stop(self):
        self.stop_event.set()

    def post(self, fn, *args):
        """Schedule fn(*args) on the main thread."""
        self._root.after(0, lambda: fn(*args))

    def log(self, msg: str):
        if self._on_log:
            self.post(self._on_log, msg)

    def run(self):
        try:
            coro = self._coro_factory()
            result = asyncio.run(coro)
            self.post(self._on_done, result)
        except Exception as exc:
            self.post(self._on_done, exc)
