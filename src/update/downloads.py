import os
import tempfile
import threading
import urllib.request

from . import paths

LUAU_SO_URL = "https://github.com/variablepy/stuffs/raw/refs/heads/main/luau.so"
_maximum_size = 32 * 1024 * 1024
_lock = threading.RLock()
_background = None
last_error = ""


def _ready(target):
    try:
        return os.path.isfile(target) and os.path.getsize(target) > 0
    except OSError:
        return False


def _replace_file(payload, target):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    handle = tempfile.NamedTemporaryFile(dir=os.path.dirname(target), prefix=".luau-", delete=False)
    temporary = handle.name
    try:
        handle.write(payload)
        handle.close()
        os.chmod(temporary, 0o755)
        os.replace(temporary, target)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def ensure_directories():
    for folder in (paths.appdatadir(), paths.scriptsdir(), paths.workspacedir(), paths.bindir()):
        os.makedirs(folder, exist_ok=True)


def fetch_luau_so():
    request = urllib.request.Request(
        LUAU_SO_URL,
        headers={"User-Agent": "BetterIncognitoV3/3.0", "Accept": "application/octet-stream"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = response.read(_maximum_size + 1)
    if not payload or len(payload) > _maximum_size:
        raise RuntimeError("the luau.so download was empty or too large")
    if not payload.startswith(b"\x7fELF"):
        raise RuntimeError("the downloaded luau.so is not a valid Linux module")
    target = paths.nativepath()
    _replace_file(payload, target)
    return target


def ensure_luau_so(force=False):
    global last_error
    with _lock:
        ensure_directories()
        target = paths.nativepath()
        if not force and _ready(target):
            if not os.access(target, os.X_OK):
                try:
                    os.chmod(target, 0o755)
                except OSError:
                    pass
            return target
        try:
            last_error = ""
            return fetch_luau_so()
        except Exception as problem:
            last_error = str(problem)
            raise RuntimeError("could not download luau.so: " + last_error)


def bootstrap(background_fetch=True):
    global _background
    with _lock:
        ensure_directories()
        target = paths.nativepath()
        missing = not _ready(target)
        if not missing:
            return target
        if background_fetch:
            if _background is None or not _background.is_alive():
                def work():
                    try:
                        ensure_luau_so()
                    except Exception:
                        pass
                _background = threading.Thread(target=work, name="bi-luau-fetch", daemon=True)
                _background.start()
            return target
        return ensure_luau_so()
