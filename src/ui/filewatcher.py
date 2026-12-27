import os
import threading
import time


class DirectoryWatcher:
    def __init__(self, roots, on_change, on_error, debounce=0.1, interval=0.25):
        self.roots = dict(roots)
        self.on_change = on_change
        self.on_error = on_error
        self.debounce = debounce
        self.interval = interval
        self._lock = threading.Lock()
        self._thread = None
        self._stop = None
        self._snapshots = {}

    def _snapshot(self, root):
        snapshot = {}
        if not os.path.isdir(root):
            return snapshot
        for base, dirs, files in os.walk(root):
            dirs.sort()
            for directory in dirs:
                path = os.path.join(base, directory)
                try:
                    info = os.stat(path)
                except OSError:
                    continue
                snapshot["d:" + os.path.relpath(path, root)] = (info.st_mtime_ns, info.st_ino)
            for name in sorted(files):
                path = os.path.join(base, name)
                try:
                    info = os.stat(path)
                except OSError:
                    continue
                snapshot[os.path.relpath(path, root)] = (
                    info.st_mtime_ns,
                    info.st_size,
                    info.st_ino,
                )
        return snapshot

    def start(self):
        with self._lock:
            if self._thread is not None:
                return
            for root, path in self.roots.items():
                os.makedirs(path, exist_ok=True)
                self._snapshots[root] = self._snapshot(path)
            self._stop = threading.Event()
            self._thread = threading.Thread(target=self._run, name="ui-files", daemon=True)
            self._thread.start()

    def _run(self):
        pending = set()
        deadline = None
        try:
            while not self._stop.is_set():
                if self._stop.wait(self.interval):
                    break
                now = time.monotonic()
                for root, path in self.roots.items():
                    snapshot = self._snapshot(path)
                    if snapshot != self._snapshots.get(root):
                        self._snapshots[root] = snapshot
                        pending.add(root)
                        deadline = now + self.debounce
                if pending and deadline is not None and now >= deadline:
                    changed = pending
                    pending = set()
                    deadline = None
                    for root in sorted(changed):
                        self.on_change(root)
        except Exception as error:
            self.on_error(error)
        finally:
            with self._lock:
                self._thread = None
                self._stop = None

    def stop(self):
        with self._lock:
            stop = self._stop
            thread = self._thread
            if stop is not None:
                stop.set()
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=2)
