import os
import sys

_BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if sys.platform == "win32":
    _LOCAL_APPDATA = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
else:
    _LOCAL_APPDATA = os.environ.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
_APP_DATA_DIR = os.path.join(_LOCAL_APPDATA, "betterincognito")
_SCRIPTS_DIR = os.path.join(_APP_DATA_DIR, "scripts")
_WORKSPACE_DIR = os.path.join(_APP_DATA_DIR, "workspace")
_BIN_DIR = os.path.join(_APP_DATA_DIR, "bin")
_COMPILE_PATH = os.path.join(_BIN_DIR, "luau-compile")


def backenddir():
    return _BASE_DIR


def localappdata():
    return _LOCAL_APPDATA


def appdatadir():
    return _APP_DATA_DIR


def scriptsdir():
    return _SCRIPTS_DIR


def workspacedir():
    return _WORKSPACE_DIR


def bindir():
    return _BIN_DIR


def compilepath():
    return _COMPILE_PATH
