import json
import os
import subprocess
import time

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
