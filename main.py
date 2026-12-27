#!/usr/bin/env python3
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.ui.interface import BetterIncognitoInterface

if __name__ == "__main__":
    try:
        from src.ui.desktop import install as install_desktop
        install_desktop()
    except Exception:
        pass
    interface = BetterIncognitoInterface()
    interface.start()
