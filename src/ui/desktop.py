import os
import sys
import tempfile
from pathlib import Path

from ..update import paths

APP_ID = "betterincognito"
APP_NAME = "BetterIncognito V3"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"


def _data_home():
    return Path(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"))


def _desktop_quote(value):
    return '"' + str(value).replace("\\", "\\\\").replace('"', '\\"').replace("`", "\\`").replace("$", "\\$") + '"'


def _write_atomic(path, content, mode=0o644):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(dir=str(path.parent), prefix=".bi-", delete=False)
    temporary = handle.name
    try:
        if isinstance(content, str):
            content = content.encode("utf-8")
        handle.write(content)
        handle.close()
        os.chmod(temporary, mode)
        os.replace(temporary, str(path))
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def install():
    data = _data_home()
    applications = data / "applications"
    icons = data / "icons" / "hicolor"
    applications.mkdir(parents=True, exist_ok=True)
    script = str(Path(paths.backenddir()) / "main.py")
    exec_line = _desktop_quote(sys.executable) + " " + _desktop_quote(script)
    entry = "\n".join((
        "[Desktop Entry]",
        "Type=Application",
        "Version=1.0",
        f"Name={APP_NAME}",
        "Comment=BetterIncognito V3 for Linux",
        f"Exec={exec_line}",
        f"Path={paths.backenddir()}",
        f"Icon={APP_ID}",
        "Terminal=false",
        "Categories=Utility;",
        "StartupNotify=true",
        f"StartupWMClass={APP_ID}",
        "",
    ))
    desktop_path = applications / (APP_ID + ".desktop")
    if not desktop_path.is_file() or desktop_path.read_text(encoding="utf-8") != entry:
        _write_atomic(desktop_path, entry)
    targets = [
        (ASSETS_DIR / "betterincognito.svg", icons / "scalable" / "apps" / (APP_ID + ".svg")),
        (ASSETS_DIR / "betterincognito.png", icons / "256x256" / "apps" / (APP_ID + ".png")),
        (ASSETS_DIR / "betterincognito-128.png", icons / "128x128" / "apps" / (APP_ID + ".png")),
        (ASSETS_DIR / "betterincognito-64.png", icons / "64x64" / "apps" / (APP_ID + ".png")),
    ]
    for source, destination in targets:
        if not source.is_file():
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.is_file() or destination.read_bytes() != source.read_bytes():
            _write_atomic(destination, source.read_bytes())
    return desktop_path
