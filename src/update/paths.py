import os
import sys


def backenddir():
    here = os.path.abspath(__file__)
    return os.path.dirname(os.path.dirname(os.path.dirname(here)))


def localappdata():
    if sys.platform == "win32":
        root = os.environ.get("LOCALAPPDATA")
        if not root:
            root = os.path.join(os.path.expanduser("~"), "AppData", "Local")
        return root
    root = os.environ.get("XDG_DATA_HOME")
    if not root:
        root = os.path.join(os.path.expanduser("~"), ".local", "share")
    return root


def appdatadir():
    return os.path.join(localappdata(), "betterincognito")


def scriptsdir():
    return os.path.join(appdatadir(), "scripts")


def workspacedir():
    return os.path.join(appdatadir(), "workspace")
