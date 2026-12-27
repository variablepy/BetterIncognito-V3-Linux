import io
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile

from . import paths

LUAU_RELEASE_API = "https://api.github.com/repos/luau-lang/luau/releases/latest"
LUAU_ZIP_URL = "https://github.com/luau-lang/luau/releases/latest/download/luau-ubuntu.zip"
LUAU_COMPILER_NAME = "luau-compile"
_lock = threading.RLock()
_prepared = False
_background = None
last_error = ""


def _compiler_ready(target):
    try:
        return os.path.isfile(target) and os.path.getsize(target) > 0
    except OSError:
        return False


def _replace_file(source, target):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    handle = tempfile.NamedTemporaryFile(dir=os.path.dirname(target), prefix=".bi-", delete=False)
    temp = handle.name
    try:
        handle.write(source)
        handle.close()
        os.chmod(temp, 0o755)
        os.replace(temp, target)
    except Exception:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise


def _write_metadata(tag, source_url, size):
    target = os.path.join(paths.bindir(), "luau-compile.json")
    payload = json.dumps({
        "name": LUAU_COMPILER_NAME,
        "tag": tag,
        "source": source_url,
        "size": size,
        "updated": int(time.time()),
    }, indent=2).encode("utf-8")
    try:
        _replace_file(payload, target)
        os.chmod(target, 0o644)
    except OSError:
        pass


def ensure_directories():
    for directory in (paths.appdatadir(), paths.scriptsdir(), paths.bindir(), paths.workspacedir()):
        os.makedirs(directory, exist_ok=True)


def migrate_scripts():
    legacy = os.path.join(paths.backenddir(), "scripts")
    target = paths.scriptsdir()
    if os.path.realpath(legacy) == os.path.realpath(target) or not os.path.isdir(legacy):
        return
    for root, dirs, files in os.walk(legacy):
        relative = os.path.relpath(root, legacy)
        destination = target if relative == "." else os.path.join(target, relative)
        os.makedirs(destination, exist_ok=True)
        for name in files:
            source = os.path.join(root, name)
            output = os.path.join(destination, name)
            if os.path.isfile(source) and not os.path.exists(output):
                try:
                    shutil.copy2(source, output)
                except OSError:
                    pass


def install_bundled_compiler():
    bundled = os.path.join(paths.backenddir(), "bin", LUAU_COMPILER_NAME)
    target = paths.compilepath()
    if not _compiler_ready(bundled) or os.path.abspath(bundled) == os.path.abspath(target):
        return False
    with open(bundled, "rb") as handle:
        payload = handle.read()
    _replace_file(payload, target)
    return True


def _release_info():
    tag = ""
    asset_url = LUAU_ZIP_URL
    try:
        request = urllib.request.Request(
            LUAU_RELEASE_API,
            headers={"User-Agent": "BetterIncognitoV3/3.0", "Accept": "application/vnd.github+json"},
        )
        with urllib.request.urlopen(request, timeout=15) as response:
            report = json.load(response)
        tag = str(report.get("tag_name", "") or "")
        for asset in report.get("assets", []):
            if asset.get("name") == "luau-ubuntu.zip" and asset.get("browser_download_url"):
                asset_url = asset["browser_download_url"]
                break
    except Exception:
        pass
    return tag, asset_url


def download_luau_compiler():
    if not sys.platform.startswith("linux"):
        raise RuntimeError("the Luau Linux compiler download is only available on Linux")
    tag, asset_url = _release_info()
    request = urllib.request.Request(
        asset_url,
        headers={"User-Agent": "BetterIncognitoV3/3.0", "Accept": "application/octet-stream"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = response.read(64 * 1024 * 1024 + 1)
    if not payload or len(payload) > 64 * 1024 * 1024:
        raise RuntimeError("the Luau release download was empty or too large")
    archive = zipfile.ZipFile(io.BytesIO(payload))
    member = None
    for name in archive.namelist():
        if os.path.basename(name) == LUAU_COMPILER_NAME:
            member = name
            break
    if member is None:
        raise RuntimeError("the Luau release archive did not contain luau-compile")
    binary = archive.read(member)
    if len(binary) < 1024 or not binary.startswith(b"\x7fELF"):
        raise RuntimeError("the downloaded luau-compile is not a valid Linux executable")
    target = paths.compilepath()
    _replace_file(binary, target)
    _write_metadata(tag, asset_url, len(binary))
    return target


def ensure_luau_compiler(force_download=False):
    global last_error
    with _lock:
        ensure_directories()
        target = paths.compilepath()
        if not force_download and _compiler_ready(target):
            if not os.access(target, os.X_OK):
                try:
                    os.chmod(target, 0o755)
                except OSError:
                    pass
            if os.access(target, os.X_OK):
                return target
        try:
            return download_luau_compiler()
        except Exception as problem:
            last_error = str(problem)
            try:
                if install_bundled_compiler():
                    return target
            except Exception:
                pass
            raise RuntimeError("could not download luau-compile: " + last_error)


def bootstrap(background_download=True):
    global _prepared, _background
    with _lock:
        if not _prepared:
            ensure_directories()
            migrate_scripts()
            _prepared = True
        target = paths.compilepath()
        missing = not _compiler_ready(target)
        if not missing:
            return target
        if background_download:
            if _background is None or not _background.is_alive():
                def work():
                    try:
                        ensure_luau_compiler()
                    except Exception:
                        pass
                _background = threading.Thread(target=work, name="bi-luau-download", daemon=True)
                _background.start()
            return target
        return ensure_luau_compiler()
