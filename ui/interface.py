import os
import sys
import json
import time
import shutil
import subprocess

if sys.platform != "win32" and os.environ.get("DISPLAY"):
    os.environ["GDK_BACKEND"] = "x11"

try:
    import win32api
except Exception:
    win32api = None

try:
    import pygetwindow as gw
except Exception:
    gw = None

try:
    import pyautogui
except Exception:
    pyautogui = None

try:
    import webview
except Exception:
    webview = None

basedir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if basedir not in sys.path:
    sys.path.insert(0, basedir)

from src.sploit import sploit
from ui.mainHTML import content as html_ui
from ui.consoleHTML import content as console_ui

scripts_path = os.path.join(basedir, "scripts")
bindir = os.path.join(basedir, "bin")

cornermovement = {
    'bottom-left': lambda bx, by, ax, ay: (bx - ax, ay - by),
    'top-left': lambda bx, by, ax, ay: (bx - ax, by - ay),
    'top-right': lambda bx, by, ax, ay: (ax - bx, ay - by),
    'bottom-right': lambda bx, by, ax, ay: (ax - bx, ay - by),
    'left': lambda bx, by, ax, ay: (bx - ax, 0),
    'right': lambda bx, by, ax, ay: (ax - bx, 0),
    'top': lambda bx, by, ax, ay: (0, by - ay),
    'bottom': lambda bx, by, ax, ay: (0, ay - by),
}

class fallbackwindow:
    def __init__(self, title="", **options):
        self.title = title
        self.on_top = bool(options.get("on_top", False))
        self.width = options.get("width", 0)
        self.height = options.get("height", 0)
        self.left = 0
        self.top = 0
        self.x = 0
        self.y = 0
        self.visible = False
        self.destroyed = False
        self.options = options

    def evaluate_js(self, *args, **kwargs):
        return None

    def minimize(self):
        return None

    def destroy(self):
        self.destroyed = True

    def hide(self):
        self.visible = False

    def show(self):
        self.visible = True

    def resize(self, width, height):
        self.width = width
        self.height = height

    def move(self, x, y):
        self.left = x
        self.top = y
        self.x = x
        self.y = y

def createwindow(title, **options):
    if webview is None:
        return fallbackwindow(title, **options)
    return webview.create_window(title, **options)

def x11pointer():
    if sys.platform == "win32":
        return None
    try:
        import ctypes

        x11 = ctypes.CDLL("libX11.so.6")
        x11.XOpenDisplay.restype = ctypes.c_void_p
        x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x11.XDefaultRootWindow.restype = ctypes.c_ulong
        x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        x11.XQueryPointer.restype = ctypes.c_int
        x11.XQueryPointer.argtypes = [
            ctypes.c_void_p, ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int),
            ctypes.POINTER(ctypes.c_uint),
        ]
        x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
        display = x11.XOpenDisplay(None)
        if not display:
            return None
        try:
            root = x11.XDefaultRootWindow(display)
            rootreturn = ctypes.c_ulong()
            childreturn = ctypes.c_ulong()
            rootx = ctypes.c_int()
            rooty = ctypes.c_int()
            winx = ctypes.c_int()
            winy = ctypes.c_int()
            mask = ctypes.c_uint()
            ok = x11.XQueryPointer(
                display, root,
                ctypes.byref(rootreturn), ctypes.byref(childreturn),
                ctypes.byref(rootx), ctypes.byref(rooty),
                ctypes.byref(winx), ctypes.byref(winy),
                ctypes.byref(mask),
            )
        finally:
            x11.XCloseDisplay(display)
        if not ok:
            return None
        return (rootx.value, rooty.value, mask.value)
    except Exception:
        return None

def linuxontop(title, enabled):
    if sys.platform == "win32":
        return
    tool = shutil.which("wmctrl")
    if not tool:
        return
    action = "add,above" if enabled else "remove,above"
    try:
        subprocess.run(
            [tool, "-r", title, "-b", action],
            timeout=2,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass

class BetterIncognitoInterfaceAPI:
    MaxWidth = 800
    MaxHeight = 450
    ConsoleWindowHidden = False

    def __init__(self):
        self._attached_window = None
        self.engine = sploit()

    def ExecuteScript(self, content: str):
        try:
            ok, detail = self.engine.run(content, show=False)
            if not ok:
                self.SendNotification(str(detail), "BetterIncognito V3")
            return json.dumps({'success': bool(ok), 'message': "" if ok else str(detail)})
        except Exception as problem:
            self.SendNotification(str(problem), "BetterIncognito V3")
            return json.dumps({'success': False, 'message': str(problem)})

    def InitInject(self):
        try:
            ok, detail = self.engine.inject(show=False)
        except Exception as problem:
            return json.dumps({'success': False, 'message': str(problem)})
        if not ok:
            return json.dumps({'success': False, 'message': str(detail)})
        runner = self.engine.runner
        if runner is None or not runner.holderaddr():
            return json.dumps({'success': False, 'message': "Attach failed: listener not found"})
        return json.dumps({'success': True, 'message': "Successfully attached!"})

    def GetStatus(self):
        runner = self.engine.runner
        attached = bool(runner is not None and runner.running and runner.usable() and runner.holderaddr())
        pid = 0
        if runner is not None and getattr(runner, "mem", None) is not None:
            pid = getattr(runner.mem, "pid", 0) or 0
        return json.dumps({'attached': attached, 'pid': int(pid)})

    def FetchAppVersion(self):
        return "3"

    def FetchIDEData(self):
        path = os.path.join(bindir, 'api-docs.json')
        if not os.path.isfile(path):
            return "{}"
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()

    def MinimizeWindow(self):
        if self._attached_window is not None:
            self._attached_window.minimize()

    def CloseWindow(self):
        try:
            self.engine.stopbridge()
        except Exception:
            pass
        if self._attached_window is not None:
            self._attached_window.destroy()
        console = getattr(BetterIncognitoInterface, 'console_window', None)
        if console is not None:
            console.destroy()

    def FetchStoredScripts(self):
        scripts = []
        if os.path.isdir(scripts_path):
            for directory in os.listdir(scripts_path):
                if directory.endswith(('.lua', '.luau', '.txt')):
                    filePath = os.path.join(scripts_path, directory)
                    with open(filePath, 'r', encoding='utf-8') as file:
                        scripts.append({'name': directory, 'content': file.read()})
        return json.dumps(scripts)

    def SaveAllScripts(self, files_list):
        os.makedirs(scripts_path, exist_ok=True)
        for file in files_list:
            file_name = file['fileName']
            content = file['content']
            if not file_name.endswith('.lua'):
                file_name += '.lua'
            file_path = os.path.join(scripts_path, file_name)
            with open(file_path, 'w') as f:
                f.write(content)

    def SaveTabs(self, tabsData):
        os.makedirs(bindir, exist_ok=True)
        with open(os.path.join(bindir, 'save.json'), 'w', encoding="utf-8") as file:
            file.write(tabsData)

    def LoadTabs(self):
        path = os.path.join(bindir, 'save.json')
        try:
            if os.path.exists(path):
                with open(path, 'r', encoding="utf-8") as file:
                    data_json = json.loads(file.read())
                    return json.dumps({'tabs': data_json, 'count': len(data_json)})
            else:
                return json.dumps({'tabs': [], 'count': 0})
        except json.JSONDecodeError:
            return json.dumps({'tabs': [], 'count': 0})

    def CreateScriptFile(self, file_name):
        os.makedirs(scripts_path, exist_ok=True)
        file_path = os.path.join(scripts_path, file_name)
        with open(file_path, 'w') as file:
            file.write('print("BETTER INCOGNITO V3 ON TOP!!")')

    def SaveScriptFile(self, file_name, content):
        if not file_name.endswith('.lua') and not file_name.endswith('.luau'):
            file_name += '.lua'
        os.makedirs(scripts_path, exist_ok=True)
        file_path = os.path.join(scripts_path, file_name)
        with open(file_path, 'w') as file:
            file.write(content)

    def ConsoleWindow(self):
        console = getattr(BetterIncognitoInterface, 'console_window', None)
        if console is not None:
            if not self.ConsoleWindowHidden:
                console.hide()
                self.ConsoleWindowHidden = True
            else:
                console.show()
                self.ConsoleWindowHidden = False
        else:
            BetterIncognitoInterface.console_window = createwindow(
                'BetterIncognito V3 Console',
                html=console_ui,
                height=400, width=700,
                background_color='#242424',
                on_top=True, frameless=True,
                easy_drag=False, zoomable=False,
                js_api=self.interface_api
            )

    def MinimizeConsole(self):
        console = getattr(BetterIncognitoInterface, 'console_window', None)
        if console is not None:
            try:
                console.minimize()
            except Exception:
                pass

    def CloseConsole(self):
        console = getattr(BetterIncognitoInterface, 'console_window', None)
        if console is not None:
            try:
                console.hide()
            except Exception:
                pass
        self.ConsoleWindowHidden = True

    def messageHandler(self, data):
        console = getattr(BetterIncognitoInterface, 'console_window', None)
        if console is not None:
            console.evaluate_js(f'printMessage(...{json.dumps(data["args"])})')

    def SendNotification(self, data, title="BetterIncognito V3"):
        if self._attached_window is not None:
            self._attached_window.evaluate_js(f"showNotification('{data}', '{title}');")

    def windowgeometry(self):
        window = self._attached_window
        if window is None:
            return None
        left = getattr(window, "x", None)
        top = getattr(window, "y", None)
        width = getattr(window, "width", None)
        height = getattr(window, "height", None)
        if left is None or top is None or width is None or height is None:
            return None
        return (left, top, width, height)

    def linuxresize(self, corner):
        pointer = x11pointer()
        if pointer is None:
            return
        geometry = self.windowgeometry()
        if geometry is None:
            return
        winXbefore, winYbefore, winWbefore, winHbefore = geometry
        beforex, beforey, mask = pointer
        if not (mask & 0x100):
            return
        window = self._attached_window
        movement = cornermovement.get(corner)
        if movement is None:
            return
        while True:
            current = x11pointer()
            if current is None:
                break
            afterx, aftery, currentmask = current
            if not (currentmask & 0x100):
                break
            totalx, totaly = movement(beforex, beforey, afterx, aftery)
            newX, newY = winXbefore, winYbefore
            newWidth = winWbefore + totalx if corner not in ['top', 'bottom'] else winWbefore
            newHeight = winHbefore + totaly if corner not in ['left', 'right'] else winHbefore
            try:
                window.resize(max(newWidth, self.MaxWidth), max(newHeight, self.MaxHeight))
            except Exception:
                break
            if newWidth >= self.MaxWidth and newHeight >= self.MaxHeight:
                newX = winXbefore if 'right' in corner or corner in ['top', 'bottom'] else winXbefore - totalx
                newY = winYbefore if 'bottom' in corner or corner in ['left', 'right'] else winYbefore - totaly
                try:
                    window.move(newX, newY)
                except Exception:
                    break
            beforex, beforey = afterx, aftery
            winXbefore, winYbefore = newX, newY
            time.sleep(0.001)

    def startResize(self, corner):
        if win32api is not None and gw is not None and pyautogui is not None:
            LEFT_MOUSE_BUTTON = 0x01

            stateLeft = win32api.GetAsyncKeyState(LEFT_MOUSE_BUTTON)
            beforex, beforey = pyautogui.position()

            window = gw.getWindowsWithTitle('BetterIncognito V3')[0]
            winXbefore, winYbefore = window.left, window.top
            winWbefore, winHbefore = window.width, window.height

            cornerMovement = cornermovement

            while True:
                currentState = win32api.GetAsyncKeyState(LEFT_MOUSE_BUTTON) & 0x8000
                if currentState != stateLeft:
                    stateLeft = currentState
                    if currentState == 0:
                        break

                afterx, aftery = pyautogui.position()

                totalx, totaly = cornerMovement[corner](beforex, beforey, afterx, aftery)
                newX, newY = winXbefore, winYbefore
                newWidth = winWbefore + totalx if corner not in ['top', 'bottom'] else winWbefore
                newHeight = winHbefore + totaly if corner not in ['left', 'right'] else winHbefore

                window.resizeTo(max(newWidth, self.MaxWidth), max(newHeight, self.MaxHeight))

                if (newWidth >= self.MaxWidth and newHeight >= self.MaxHeight):
                    newX = winXbefore if 'right' in corner or corner in ['top', 'bottom'] else winXbefore - totalx
                    newY = winYbefore if 'bottom' in corner or corner in ['left', 'right'] else winYbefore - totaly

                    window.moveTo(newX, newY)

                beforex, beforey = afterx, aftery
                winXbefore, winYbefore = newX, newY
                winXbefore, winYbefore = newX, newY

                time.sleep(0.001)
            return
        self.linuxresize(corner)

    def topMost(self, arg: str):
        enabled = arg == 'enable'
        if self._attached_window is not None:
            try:
                self._attached_window.on_top = enabled
            except Exception:
                pass
            title = getattr(self._attached_window, "title", "BetterIncognito V3")
            linuxontop(title, enabled)
        else:
            linuxontop("BetterIncognito V3", enabled)

class BetterIncognitoInterface:
    main_window = None
    console_window = None
    interface_api: BetterIncognitoInterfaceAPI = None

    def __init__(self):
        self.interface_api = BetterIncognitoInterfaceAPI()
        self.main_window = createwindow(
            'BetterIncognito V3',
            html=html_ui,
            height=525, width=980,
            background_color='#242424',
            on_top=False, frameless=True,
            easy_drag=False, zoomable=False,
            js_api=self.interface_api, resizable=True
        )
        self.interface_api._attached_window = self.main_window

    def start(self):
        if webview is None:
            sys.stderr.write("pywebview is not available on this system; install pywebview (GTK/WebKit2 or Qt) or run entry.py for the console interface\n")
            sys.stderr.flush()
            return False
        webview.start(debug=False)
        return True
