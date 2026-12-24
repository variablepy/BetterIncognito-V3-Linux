import ctypes
import sys

win32 = sys.platform == "win32"

inputkeyboard = 1
keyeventfkeyup = 0x0002
keyeventfscancode = 0x0008
escapecode = 0x01
tabcode = 0x0F

if win32:
    import ctypes.wintypes as wt

    user32 = ctypes.WinDLL("user32", use_last_error=True)

    enumproc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    class mouseinput(ctypes.Structure):
        _fields_ = [
            ("dx", wt.LONG),
            ("dy", wt.LONG),
            ("mousedata", wt.DWORD),
            ("dwflags", wt.DWORD),
            ("time", wt.DWORD),
            ("dwextrainfo", ctypes.c_void_p),
        ]

    class keyboardinput(ctypes.Structure):
        _fields_ = [
            ("wvk", wt.WORD),
            ("wscan", wt.WORD),
            ("dwflags", wt.DWORD),
            ("time", wt.DWORD),
            ("dwextrainfo", ctypes.c_void_p),
        ]

    class hardwareinput(ctypes.Structure):
        _fields_ = [
            ("umsg", wt.DWORD),
            ("wparaml", wt.WORD),
            ("wparamh", wt.WORD),
        ]

    class inputunion(ctypes.Union):
        _fields_ = [
            ("mi", mouseinput),
            ("ki", keyboardinput),
            ("hi", hardwareinput),
        ]

    class inputrecord(ctypes.Structure):
        _fields_ = [("type", wt.DWORD), ("data", inputunion)]

    user32.EnumWindows.argtypes = [enumproc, wt.LPARAM]
    user32.EnumWindows.restype = wt.BOOL
    user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
    user32.GetWindowThreadProcessId.restype = wt.DWORD
    user32.IsWindowVisible.argtypes = [wt.HWND]
    user32.IsWindowVisible.restype = wt.BOOL
    user32.GetForegroundWindow.restype = wt.HWND
    user32.SetForegroundWindow.argtypes = [wt.HWND]
    user32.SetForegroundWindow.restype = wt.BOOL
    user32.BringWindowToTop.argtypes = [wt.HWND]
    user32.BringWindowToTop.restype = wt.BOOL
    user32.AttachThreadInput.argtypes = [wt.DWORD, wt.DWORD, wt.BOOL]
    user32.AttachThreadInput.restype = wt.BOOL
    user32.SendInput.argtypes = [wt.UINT, ctypes.POINTER(inputrecord), ctypes.c_int]
    user32.SendInput.restype = wt.UINT

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentThreadId.restype = wt.DWORD

    def findwindow(pid):
        result = [None]

        def visitor(handle, parameter):
            owner = wt.DWORD(0)
            user32.GetWindowThreadProcessId(handle, ctypes.byref(owner))
            if owner.value == pid and user32.IsWindowVisible(handle):
                result[0] = handle
                return False
            return True

        callback = enumproc(visitor)
        user32.EnumWindows(callback, 0)
        return result[0]

    def getforegroundwindow():
        return user32.GetForegroundWindow()

    def foreground(handle):
        if not handle:
            return False
        if user32.GetForegroundWindow() == handle:
            return True
        current = user32.GetForegroundWindow()
        ownerthead = wt.DWORD(0)
        if current:
            user32.GetWindowThreadProcessId(current, ctypes.byref(ownerthead))
        thisthread = kernel32.GetCurrentThreadId()
        if ownerthead.value:
            user32.AttachThreadInput(thisthread, ownerthead.value, True)
            user32.BringWindowToTop(handle)
            user32.SetForegroundWindow(handle)
            user32.AttachThreadInput(thisthread, ownerthead.value, False)
        else:
            user32.BringWindowToTop(handle)
            user32.SetForegroundWindow(handle)
        return user32.GetForegroundWindow() == handle

    def pressescape():
        down = inputrecord()
        down.type = inputkeyboard
        down.data.ki.wvk = 0
        down.data.ki.wscan = escapecode
        down.data.ki.dwflags = keyeventfscancode
        up = inputrecord()
        up.type = inputkeyboard
        up.data.ki.wvk = 0
        up.data.ki.wscan = escapecode
        up.data.ki.dwflags = keyeventfscancode | keyeventfkeyup
        sequence = (inputrecord * 2)(down, up)
        result = user32.SendInput(2, sequence, ctypes.sizeof(inputrecord))
        return result == 2

    def presstab():
        down = inputrecord()
        down.type = inputkeyboard
        down.data.ki.wvk = 0
        down.data.ki.wscan = tabcode
        down.data.ki.dwflags = keyeventfscancode
        up = inputrecord()
        up.type = inputkeyboard
        up.data.ki.wvk = 0
        up.data.ki.wscan = tabcode
        up.data.ki.dwflags = keyeventfscancode | keyeventfkeyup
        sequence = (inputrecord * 2)(down, up)
        result = user32.SendInput(2, sequence, ctypes.sizeof(inputrecord))
        return result == 2
else:
    import json
    import os
    import subprocess
    import time

    user32 = None
    kernel32 = None
    enumproc = None
    mouseinput = None
    keyboardinput = None
    hardwareinput = None
    inputunion = None
    inputrecord = None

    daemonpid = [None]
    daemonwarm = [0.0]

    def socketshort():
        runtime = os.environ.get("XDG_RUNTIME_DIR", "/run/user/1000")
        return os.path.join(runtime, "ydotool.sock")

    def kwinrows():
        try:
            result = subprocess.run(
                ["busctl", "--user", "--json=short", "call", "org.kde.KWin", "/WindowsRunner", "org.kde.krunner1", "Match", "s", "Sober"],
                capture_output=True,
                text=True,
                timeout=3,
            )
        except Exception:
            return []
        if result.returncode != 0:
            return []
        try:
            payload = json.loads(result.stdout)
        except ValueError:
            return []
        data = payload.get("data", []) if isinstance(payload, dict) else payload
        if data and isinstance(data[0], list):
            if data[0] and isinstance(data[0][0], list):
                return data[0]
            return data
        return []

    def findwindow(pid):
        for row in kwinrows():
            if not isinstance(row, list) or len(row) < 2:
                continue
            if row[1] == "Sober":
                return row[0]
        for row in kwinrows():
            if isinstance(row, list) and len(row) >= 2 and "sober" in str(row[1]).lower():
                return row[0]
        return None

    def getforegroundwindow():
        return ""

    def foreground(handle):
        if not handle:
            return False
        try:
            result = subprocess.run(
                ["busctl", "--user", "call", "org.kde.KWin", "/WindowsRunner", "org.kde.krunner1", "Run", "ss", str(handle), ""],
                capture_output=True,
                text=True,
                timeout=3,
            )
            return result.returncode == 0
        except Exception:
            return False

    def ensuredaemon():
        sock = socketshort()
        running = daemonpid[0] is not None and daemonpid[0].poll() is None
        if not running and not os.path.exists(sock):
            try:
                daemonpid[0] = subprocess.Popen(
                    ["ydotoold", "--socket-path=" + sock, "--socket-perm=0600"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True,
                )
                daemonwarm[0] = time.time()
            except Exception:
                return ""
        elif not running and os.path.exists(sock):
            daemonwarm[0] = daemonwarm[0] or 0.0
        if not os.path.exists(sock):
            for _ in range(20):
                time.sleep(0.05)
                if os.path.exists(sock):
                    break
        if time.time() - daemonwarm[0] < 0.6:
            time.sleep(0.6 - (time.time() - daemonwarm[0]))
        return sock

    def sendkey(code):
        sock = ensuredaemon()
        if not sock:
            return False
        env = dict(os.environ)
        env["YDOTOOL_SOCKET"] = sock
        try:
            first = subprocess.run(["ydotool", "key", str(code) + ":1"], env=env, capture_output=True, timeout=3)
            time.sleep(0.07)
            second = subprocess.run(["ydotool", "key", str(code) + ":0"], env=env, capture_output=True, timeout=3)
            return first.returncode == 0 and second.returncode == 0
        except Exception:
            return False

    def pressescape():
        return sendkey(1)

    def presstab():
        return sendkey(15)
