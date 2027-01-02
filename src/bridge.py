import base64
import hashlib
import json
import math
import os
import secrets
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from .execution import bytecode, chunkpool, chunkservice
from .rbx import luastate
from .update import paths

baseport = 6482
port = baseport
portrange = 160

blockedextensions = (
    ".exe", ".com", ".scr", ".pif", ".cpl", ".msc", ".bat", ".cmd", ".ps1",
    ".psd1", ".vbs", ".vbe", ".js", ".jse", ".wsf", ".wsh", ".hta", ".scf",
    ".lnk", ".zip", ".rar", ".7z", ".cab", ".iso", ".img", ".xml", ".msi",
    ".msp", ".reg", ".inf", ".url",
)

class denied(Exception):
    pass

class pending:
    class ticket:
        def __init__(self, source):
            self.source = source
            self.ok = False
            self.message = ""
            self.done = threading.Event()

    def __init__(self):
        self.condition = threading.Condition()
        self.items = deque()

    def offer(self, body):
        item = pending.ticket(body)
        with self.condition:
            self.items.append(item)
            self.condition.notify_all()
        return item

    def take(self, timeout=2.5):
        deadline = time.monotonic() + timeout
        with self.condition:
            while not self.items:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return None
                self.condition.wait(remaining)
            return self.items.popleft()

    def flush(self, message):
        with self.condition:
            items = list(self.items)
            self.items.clear()
        for item in items:
            item.message = message
            item.done.set()

    def waiting(self):
        with self.condition:
            return bool(self.items)

queue = pending()
listener = {"active": False, "port": port, "container": "", "generation": 0}
servers = []
tp_queue = deque()
tp_lock = threading.Lock()
gc_collect_lock = threading.RLock()
gclock = gc_collect_lock
gc_cond = threading.Condition()
gc_waiting_debug = [0]
gc_completed_debug = [0]
gc_chunk_budget = 0.08


def queue_teleport(source):
    if not isinstance(source, str) or not source.strip():
        return "fail"
    with tp_lock:
        tp_queue.append(source)
    return "ok"


def drain_teleport_queue():
    with tp_lock:
        items = list(tp_queue)
        tp_queue.clear()
    return items


def clear_teleport_queue():
    with tp_lock:
        tp_queue.clear()
    return "ok"


class raknetqueue:
    def __init__(self):
        self.lock = threading.Condition()
        self.items = deque()
        self.decisions = {}
        self.counter = 0
        self.connected = True
        self.suppressed = {}
        self.generation = None
        self.maxitems = 1024
        self.startedkey = None
        self.lastrefresh = 0.0
        self.error = ""

    def generationcheck(self, generation):
        if generation is None:
            return
        value = str(generation)
        if self.generation == value:
            return
        if self.generation is not None:
            with self.lock:
                self.items.clear()
                self.decisions.clear()
                self.suppressed.clear()
                self.lock.notify_all()
        self.generation = value

    def suppress(self, data):
        digest = hashlib.sha1(data).hexdigest()
        with self.lock:
            entry = self.suppressed.get(digest)
            count = 1
            if entry is not None and entry[1] > time.monotonic():
                count = entry[0] + 1
            self.suppressed[digest] = [count, time.monotonic() + 0.5]
        return digest

    def unsuppress(self, digest):
        with self.lock:
            entry = self.suppressed.get(digest)
            if entry is None:
                return
            if entry[0] <= 1:
                self.suppressed.pop(digest, None)
            else:
                entry[0] -= 1

    def dropcheck(self, data):
        digest = hashlib.sha1(data).hexdigest()
        with self.lock:
            entry = self.suppressed.get(digest)
            if entry is None:
                return False
            if entry[1] <= time.monotonic():
                self.suppressed.pop(digest, None)
                return False
            if entry[0] <= 1:
                self.suppressed.pop(digest, None)
            else:
                entry[0] -= 1
            return True

    def offer(self, direction, data, packetid=None, priority=None, reliability=None, token=None):
        if isinstance(data, str):
            try:
                data = data.encode("latin-1")
            except UnicodeEncodeError:
                data = data.encode("utf-8")
        elif isinstance(data, (bytearray, memoryview)):
            data = bytes(data)
        if not isinstance(data, bytes):
            data = b""
        if self.dropcheck(data):
            return None
        valueid = None
        if packetid is not None and not isinstance(packetid, bool):
            try:
                valueid = int(packetid)
            except Exception:
                valueid = None
        text = str(direction).lower()
        if direction is True or text in ("send", "out", "outgoing", "write", "true", "1"):
            way = "send"
        else:
            way = "receive"
        with self.lock:
            if token is None:
                self.counter += 1
                token = self.counter
            else:
                try:
                    token = int(token)
                except Exception:
                    token = str(token)
            event = {
                "token": token,
                "direction": way,
                "id": valueid,
                "priority": priority,
                "reliability": reliability,
                "data": data,
            }
            self.items.append(event)
            while len(self.items) > self.maxitems:
                self.items.popleft()
            self.lock.notify_all()
        return event

    def take(self, maxcount=512, timeout=0.0):
        with self.lock:
            if not self.items and timeout > 0:
                self.lock.wait(timeout)
            taken = []
            while self.items and len(taken) < maxcount:
                taken.append(self.items.popleft())
            return taken

    def decide(self, token, blocked):
        with self.lock:
            self.decisions[token] = {"blocked": bool(blocked), "time": time.monotonic()}
            if len(self.decisions) > 4096:
                oldest = next(iter(self.decisions))
                self.decisions.pop(oldest, None)
            self.lock.notify_all()

    def decision(self, token, timeout=0.0):
        deadline = time.monotonic() + max(0.0, timeout)
        with self.lock:
            while True:
                value = self.decisions.get(token)
                if value is not None:
                    return value["blocked"]
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return None
                self.lock.wait(remaining)

    def clear(self):
        with self.lock:
            self.items.clear()
            self.decisions.clear()
            self.suppressed.clear()
            self.lock.notify_all()

    def reset(self):
        self.clear()
        self.generation = None
        self.connected = True
        self.error = ""


rakqueue = raknetqueue()


def rakhookmodule():
    try:
        from .rbx import hooks as module
        return module
    except Exception:
        return None


def rakfield(item, names, default=None):
    if isinstance(item, dict):
        for name in names:
            if name in item and item[name] is not None:
                return item[name]
        return default
    for name in names:
        value = getattr(item, name, None)
        if value is not None:
            return value
    return default


def rakdecode(value, encoding=None):
    if value is None:
        return b""
    if isinstance(value, (bytes, bytearray, memoryview)):
        return bytes(value)
    if isinstance(value, str):
        if encoding == "base64":
            try:
                return base64.b64decode(value)
            except Exception:
                return b""
        try:
            return value.encode("latin-1")
        except UnicodeEncodeError:
            return value.encode("utf-8")
    if isinstance(value, (list, tuple)):
        try:
            return bytes(value)
        except Exception:
            return b""
    return b""


def raknormitem(item):
    directionnames = ("send", "receive", "out", "outgoing", "in", "incoming")
    if isinstance(item, (tuple, list)):
        if not item:
            return None
        direction = "receive"
        packetid = None
        priority = None
        reliability = None
        token = None
        if len(item) >= 2 and isinstance(item[0], str) and item[0].lower() in directionnames:
            direction = item[0]
            data = item[1]
            if len(item) > 2:
                packetid = item[2]
        else:
            data = item[-1]
            if len(item) >= 2 and isinstance(item[0], int) and not isinstance(item[0], bool):
                packetid = item[0]
        data = rakdecode(data)
    else:
        direction = rakfield(item, ("direction", "dir", "kind", "way"), "receive")
        data = rakfield(item, ("data", "payload", "bytes", "buffer", "body", "raw"))
        if data is None:
            encoded = rakfield(item, ("data64", "base64", "b64"))
            data = rakdecode(encoded, "base64") if encoded is not None else b""
        else:
            data = rakdecode(data, rakfield(item, ("encoding", "codec")))
        packetid = rakfield(item, ("id", "packetid", "pid"))
        priority = rakfield(item, ("priority", "prio"))
        reliability = rakfield(item, ("reliability", "reliable"))
        token = rakfield(item, ("token", "seq", "sequence", "index"))
    return {
        "direction": direction,
        "data": data,
        "packetid": packetid,
        "priority": priority,
        "reliability": reliability,
        "token": token,
    }


def raksyncpending():
    module = rakhookmodule()
    if module is None:
        return
    pull = getattr(module, "pending", None)
    if pull is None:
        pull = getattr(module, "drain", None)
    if pull is None:
        return
    try:
        items = pull()
    except Exception as issue:
        rakqueue.error = str(issue)
        return
    if items is None:
        return
    if isinstance(items, dict):
        inner = items.get("events")
        if inner is not None and not isinstance(inner, dict):
            items = inner
        elif isinstance(inner, dict):
            items = list(inner.values())
        else:
            items = list(items.values())
    count = 0
    for item in items:
        count += 1
        if count > 1024:
            break
        try:
            event = raknormitem(item)
        except Exception:
            event = None
        if event is None:
            continue
        rakqueue.offer(event["direction"], event["data"], event["packetid"], event["priority"], event["reliability"], event["token"])


def rakensurehooks(runner):
    module = rakhookmodule()
    if module is None or runner is None:
        return
    start = getattr(module, "start", None)
    if start is None:
        start = getattr(module, "install", None)
    if start is None:
        return
    mem = getattr(runner, "mem", None)
    root = getattr(runner, "root", None)
    offs = getattr(runner, "offs", None)
    key = (id(mem), getattr(root, "addr", 0) or 0)
    if rakqueue.startedkey == key:
        return
    try:
        import inspect
        count = len(inspect.signature(start).parameters)
    except Exception:
        count = 3
    try:
        if count == 0:
            result = start()
        elif count == 1:
            result = start(mem)
        elif count == 2:
            result = start(mem, root)
        else:
            result = start(mem, root, offs)
        if result is False:
            rakqueue.error = "the raknet hooks refused to start"
            return
        rakqueue.startedkey = key
        rakqueue.error = ""
    except Exception as issue:
        rakqueue.error = str(issue)


def rakrefreshhooks(runner):
    module = rakhookmodule()
    if module is None or runner is None:
        return
    fn = getattr(module, "refresh", None)
    if fn is None:
        return
    now = time.monotonic()
    if now - rakqueue.lastrefresh < 0.3:
        return
    rakqueue.lastrefresh = now
    try:
        fn(getattr(runner, "mem", None), getattr(runner, "root", None), getattr(runner, "offs", None))
    except Exception as issue:
        rakqueue.error = str(issue)


def rakhookdecide(token, blocked):
    module = rakhookmodule()
    if module is None:
        return
    fn = getattr(module, "decide", None)
    if fn is None:
        return
    try:
        fn(token, blocked)
    except TypeError:
        try:
            fn(token=token, blocked=blocked)
        except Exception:
            pass
    except Exception:
        pass


def rakinjectreceive(data):
    module = rakhookmodule()
    if module is None:
        return False
    fn = getattr(module, "injectreceive", None)
    if fn is None:
        fn = getattr(module, "receivepacket", None)
    if fn is None:
        return False
    try:
        result = fn(data)
    except Exception as issue:
        rakqueue.error = str(issue)
        return False
    if result is False:
        return False
    if isinstance(result, tuple) and result and result[0] is False:
        return False
    return True


def raksendpacket(data):
    module = rakhookmodule()
    if module is None:
        return False
    fn = getattr(module, "sendpacket", None)
    if fn is None:
        return False
    try:
        result = fn(data)
    except Exception as issue:
        rakqueue.error = str(issue)
        return False
    if result is False:
        return False
    if isinstance(result, tuple) and result and result[0] is False:
        return False
    return True


def rakstophooks():
    module = rakhookmodule()
    if module is None:
        return
    fn = getattr(module, "stop", None)
    if fn is None:
        return
    try:
        fn()
    except Exception:
        pass


def rakoffer(direction, data, packetid=None, priority=None, reliability=None, token=None):
    return rakqueue.offer(direction, data, packetid, priority, reliability, token)


def raktake(maxcount=512, timeout=0.0):
    return rakqueue.take(maxcount, timeout)


def rakdecision(token, blocked):
    rakqueue.decide(token, blocked)
    rakhookdecide(token, blocked)


def rakwait(token, timeout=0.0):
    return rakqueue.decision(token, timeout)


def raknetpoll(body):
    if not isinstance(body, dict):
        body = {}
    rakqueue.generationcheck(body.get("generation"))
    rakensurehooks(listener.get("runner"))
    rakrefreshhooks(listener.get("runner"))
    raksyncpending()
    try:
        maxcount = max(1, min(1024, int(body.get("max", 256))))
    except Exception:
        maxcount = 256
    events = rakqueue.take(maxcount, 0.0)
    out = []
    for event in events:
        data = event["data"]
        item = {
            "token": event["token"],
            "direction": event["direction"],
            "id": event["id"] if event["id"] is not None else (data[0] if data else 0),
            "size": len(data),
            "data": base64.b64encode(data).decode("ascii"),
        }
        if event.get("priority") is not None:
            item["priority"] = event["priority"]
        if event.get("reliability") is not None:
            item["reliability"] = event["reliability"]
        out.append(item)
    result = {"ok": True, "events": out, "connected": bool(rakqueue.connected)}
    if rakqueue.error:
        result["error"] = rakqueue.error
        rakqueue.error = ""
    return json.dumps(result)


def raknetdecide(body):
    decisions = body.get("decisions") if isinstance(body, dict) else None
    if isinstance(decisions, dict):
        decisions = [decisions]
    if not isinstance(decisions, list):
        decisions = []
    count = 0
    for decision in decisions:
        if not isinstance(decision, dict):
            continue
        token = decision.get("token")
        if token is None:
            continue
        blocked = bool(decision.get("blocked"))
        rakqueue.decide(token, blocked)
        rakhookdecide(token, blocked)
        count += 1
    return json.dumps({"ok": True, "count": count})


def rakinject(body):
    if not isinstance(body, dict):
        body = {}
    raw = body.get("data")
    if isinstance(raw, str):
        try:
            data = base64.b64decode(raw)
        except Exception:
            data = b""
    else:
        data = rakdecode(raw)
    if not data and isinstance(body.get("text"), str):
        data = body["text"].encode("utf-8")
    event = rakqueue.offer(
        body.get("direction", "receive"),
        data,
        body.get("id"),
        body.get("priority"),
        body.get("reliability"),
        body.get("token"),
    )
    if event is None:
        return json.dumps({"ok": False, "dropped": True})
    return json.dumps({"ok": True, "token": event["token"], "size": len(event["data"])})


def raknetsend(body):
    if not isinstance(body, dict):
        body = {}
    raw = body.get("data")
    if isinstance(raw, str):
        try:
            data = base64.b64decode(raw)
        except Exception:
            data = b""
    else:
        data = rakdecode(raw)
    rakensurehooks(listener.get("runner"))
    ok = raksendpacket(data)
    result = {"ok": bool(ok), "connected": bool(rakqueue.connected)}
    if not ok:
        result["reason"] = rakqueue.error or "the raknet hooks are unavailable"
    return json.dumps(result)


def raknetreceive(body):
    if not isinstance(body, dict):
        body = {}
    raw = body.get("data")
    if isinstance(raw, str):
        try:
            data = base64.b64decode(raw)
        except Exception:
            data = b""
    else:
        data = rakdecode(raw)
    rakensurehooks(listener.get("runner"))
    digest = rakqueue.suppress(data)
    ok = rakinjectreceive(data)
    if not ok:
        rakqueue.unsuppress(digest)
    return json.dumps({"ok": bool(ok), "injected": bool(ok)})


def raknetstats(body):
    return json.dumps({"ok": True, "connected": bool(rakqueue.connected), "events": len(rakqueue.items)})


def gc_instances_init(body):
    runner = listener.get("runner")
    if runner is None or not runner.usable() or runner.root is None:
        return json.dumps({"ok": False, "count": 0})
    holder = runner.holder()
    if holder is None or not holder.addr:
        return json.dumps({"ok": False, "count": 0})
    if not getattr(runner, "ov_value_off", 0):
        probe_name = body.get("probe", "bi_ov_probe")
        probe = holder.findchild(probe_name)
        if probe is None or not probe.addr:
            return json.dumps({"ok": False, "count": 0})
        runner.ov_value_off = luastate.find_object_value_offset(runner.mem, probe.addr, runner.root.addr)
    if not runner.ov_value_off:
        return json.dumps({"ok": False, "count": 0})
    runner.gc_snapshot = luastate.walk_gc_instances(runner.mem, runner.root, runner.offs)
    return json.dumps({"ok": True, "count": len(runner.gc_snapshot)})


def gc_instances_batch(body):
    runner = listener.get("runner")
    if runner is None or not runner.usable() or not getattr(runner, "ov_value_off", 0):
        return json.dumps({"filled": 0})
    snapshot = getattr(runner, "gc_snapshot", None) or []
    start = max(0, int(body.get("start", 0)))
    count = max(0, min(64, int(body.get("count", 64))))
    if start >= len(snapshot) or count == 0:
        runner.gc_snapshot = []
        return json.dumps({"filled": 0})
    holder = runner.holder()
    if holder is None or not holder.addr:
        return json.dumps({"filled": 0})
    folder = holder.findchild(body.get("folder", "bi_marshal"))
    if folder is None or not folder.addr:
        return json.dumps({"filled": 0})
    prefix = body.get("prefix", "bi_ov_")
    slots = {child.name(): child for child in folder.children()}
    filled = 0
    end = min(len(snapshot), start + count)
    for idx in range(start, end):
        slot = slots.get(f"{prefix}{filled + 1}")
        if slot is None or not slot.addr:
            break
        inst_ptr, ctrl_ptr = snapshot[idx]
        if luastate.write_object_value(runner.mem, slot.addr, runner.ov_value_off, inst_ptr, ctrl_ptr):
            filled += 1
    if end >= len(snapshot):
        runner.gc_snapshot = []
    return json.dumps({"filled": filled})


def _gc_ptr_valid(address):
    return isinstance(address, int) and 0x10000 <= address <= 0x7FFFFFFFFFFF


def _gc_page_blocks(mem, header, offs, currentwhite, wanted=None):
    block_size = header.get("block_size", 0)
    count = header.get("count", 0)
    data = header.get("data", 0)
    if block_size <= 0 or count <= 0 or not _gc_ptr_valid(data):
        return
    total = count * block_size
    free_off = offs.get("LuaPage.FreeNext", 0x30)
    page = header.get("page", 0)
    start = header.get("free_next", 0) + block_size
    if start < 0:
        start = 0
    if start >= total:
        return
    processed = total
    passes = 0
    dead = (currentwhite & 3) ^ 3
    while passes < 8 and start < processed:
        passes += 1
        length = processed - start
        if length <= 0 or length > 0x800000:
            break
        try:
            region = mem.readbytes(data + start, length)
        except Exception:
            break
        if len(region) < length or len(region) < 3:
            break
        blocks = (length + block_size - 1) // block_size
        valid = (len(region) - 3) // block_size + 1
        if valid < blocks:
            blocks = valid
        if blocks <= 0:
            break
        base = data + start
        tags = region[1:1 + blocks * block_size:block_size]
        marks = region[2:2 + blocks * block_size:block_size]
        for index, tag in enumerate(tags):
            if not tag:
                continue
            if wanted is not None and tag not in wanted:
                continue
            if (marks[index] & 0x0B) == dead:
                continue
            yield base + index * block_size, tag
        processed = start
        try:
            raw = mem.readbytes(page + free_off, 4)
        except Exception:
            break
        if len(raw) < 4:
            break
        free_next = struct.unpack("<i", raw)[0]
        newstart = free_next + block_size
        if newstart < 0:
            newstart = 0
        if newstart >= start:
            break
        start = newstart


def _gc_settle(runner, timeout=0.5):
    deadline = time.monotonic() + timeout
    while True:
        try:
            info = luastate.vm_state(runner.mem, runner.root, runner.offs, core=True)
        except Exception:
            return
        if not info or info.get("gcstate", 0) != 3:
            return
        if time.monotonic() >= deadline:
            return
        time.sleep(0.001)


def _gc_resume(runner, previous):
    for attempt in range(3):
        try:
            if luastate.resumegc(runner.mem, runner.root, runner.offs, previous, core=True):
                return True
        except Exception:
            pass
        if attempt < 2:
            time.sleep(0.002)
    return False


class gcpause:
    def __init__(self, runner):
        self.runner = runner
        self.previous = None
        self.held = False

    def start(self, delay=0.0):
        gc_collect_lock.acquire()
        ok = False
        try:
            try:
                previous = luastate.pausegc(self.runner.mem, self.runner.root, self.runner.offs, core=True)
            except Exception:
                previous = None
            if previous is None:
                return False
            self.previous = previous
            self.held = True
            if delay > 0:
                time.sleep(delay)
            _gc_settle(self.runner)
            ok = True
            return True
        finally:
            if not ok:
                if self.held:
                    self.held = False
                    try:
                        _gc_resume(self.runner, self.previous)
                    except Exception:
                        pass
                gc_collect_lock.release()

    def finish(self):
        if not self.held:
            return True
        self.held = False
        previous = self.previous
        self.previous = None
        try:
            return _gc_resume(self.runner, previous)
        finally:
            gc_collect_lock.release()


def _gc_enter_debug():
    with gc_cond:
        gc_waiting_debug[0] += 1
        gc_cond.notify_all()


def _gc_leave_debug():
    with gc_cond:
        if gc_waiting_debug[0] > 0:
            gc_waiting_debug[0] -= 1
        gc_completed_debug[0] += 1
        gc_cond.notify_all()


def _gc_cooperate(timeout=5.0):
    with gc_cond:
        if gc_waiting_debug[0] <= 0:
            return
        target = gc_completed_debug[0] + 1
        deadline = time.monotonic() + timeout
        while gc_waiting_debug[0] > 0 and gc_completed_debug[0] < target:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            gc_cond.wait(min(remaining, 0.05))


def _gc_scan_pages(runner, seen, budget, visit, wanted=None):
    mem = runner.mem
    root = runner.root
    offs = runner.offs
    pages, currentwhite = luastate.gcpages(mem, root, offs, core=True)
    deadline = time.monotonic() + budget
    progressed = False
    for header in pages:
        page = header.get("page", 0)
        if not page or page in seen:
            continue
        seen.add(page)
        progressed = True
        try:
            for address, tag in _gc_page_blocks(mem, header, offs, currentwhite, wanted):
                visit(address, tag)
        except Exception:
            pass
        if time.monotonic() >= deadline:
            break
    return progressed


def _gc_collect_chunk(runner, seen, include_tables):
    values = []

    def visit(address, tag):
        values.append((address, tag))

    wanted = (6, 7, 8) if include_tables else (7, 8)
    progressed = _gc_scan_pages(runner, seen, gc_chunk_budget, visit, wanted)
    return values, progressed


def _gc_find_holder(runner, marker_bytes):
    mem = runner.mem
    offs = runner.offs
    try:
        pages, _white = luastate.gcpages(mem, runner.root, offs, core=True)
    except Exception:
        return (None, "the Luau heap could not be read")
    if not pages:
        return (None, "result table was not found")
    marker_len = len(marker_bytes)
    tstring = 0
    table_size = offs.get("LuaTable.Size", 0x30) or 0x30
    for header in pages:
        bs = header.get("block_size", 0) or 0
        count = header.get("count", 0) or 0
        data = header.get("data", 0) or 0
        if bs <= 0 or count <= 0 or not _gc_ptr_valid(data):
            continue
        total = count * bs
        if total <= 0 or total > 0x800000:
            continue
        try:
            region = mem.readbytes(data, total)
        except Exception:
            continue
        if len(region) < total:
            continue
        pos = region.find(marker_bytes)
        while pos >= 0:
            start = pos - 0x18
            if start >= 0 and (start % bs) == 0:
                base = data + start
                head = region[start:start + 3]
                if len(head) == 3 and head[1] == 5:
                    raw_len = struct.unpack_from("<I", region, start + 0x14)[0]
                    if raw_len == marker_len:
                        tstring = base
                        break
            pos = region.find(marker_bytes, pos + 1)
        if tstring:
            break
    if not tstring:
        return (None, "result table was not found")
    packed = struct.pack("<Q", tstring)
    array_hits = []
    for header in pages:
        bs = header.get("block_size", 0) or 0
        count = header.get("count", 0) or 0
        data = header.get("data", 0) or 0
        if bs <= 0 or count <= 0 or not _gc_ptr_valid(data):
            continue
        total = count * bs
        if total <= 0 or total > 0x800000:
            continue
        try:
            region = mem.readbytes(data, total)
        except Exception:
            continue
        if len(region) < total:
            continue
        pos = region.find(packed)
        while pos >= 0:
            array_hits.append(data + pos)
            pos = region.find(packed, pos + 1)
    if not array_hits:
        return (None, "result table was not found")
    for header in pages:
        bs = header.get("block_size", 0) or 0
        count = header.get("count", 0) or 0
        data = header.get("data", 0) or 0
        if bs <= 0 or count <= 0 or not _gc_ptr_valid(data):
            continue
        total = count * bs
        if total <= 0 or total > 0x800000:
            continue
        try:
            region = mem.readbytes(data, total)
        except Exception:
            continue
        if len(region) < total:
            continue
        for off in range(0, total - 3, bs):
            if region[off + 1] != 6:
                continue
            sizearr = struct.unpack_from("<I", region, off + 8)[0]
            if sizearr <= 0:
                continue
            array = struct.unpack_from("<Q", region, off + 0x18)[0]
            if not _gc_ptr_valid(array):
                continue
            limit = array + sizearr * 16
            for hit in array_hits:
                if array <= hit < limit:
                    candidate = data + off
                    try:
                        holder = luastate.tablehasmarker(mem, candidate, marker_bytes, offs)
                    except Exception:
                        holder = None
                    if holder is not None:
                        return (holder, "")
    return (None, "result table was not found")


gchintholder = {"path": os.path.join(os.path.expanduser("~/.local/share/betterincognito"), "gchint.json"), "lock": threading.Lock()}


def gchintload():
    with gchintholder["lock"]:
        try:
            with open(gchintholder["path"], "r") as handle:
                data = json.load(handle)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}


def gchintsave(tables, value):
    key = "tables" if tables else "funcs"
    with gchintholder["lock"]:
        try:
            try:
                with open(gchintholder["path"], "r") as handle:
                    data = json.load(handle)
                if not isinstance(data, dict):
                    data = {}
            except Exception:
                data = {}
            data[key] = int(value)
            os.makedirs(os.path.dirname(gchintholder["path"]), exist_ok=True)
            temp = gchintholder["path"] + ".tmp"
            with open(temp, "w") as handle:
                json.dump(data, handle)
            os.replace(temp, gchintholder["path"])
        except Exception:
            return


def gchint(body):
    tables = bool(body.get("tables", False))
    data = gchintload()
    key = "tables" if tables else "funcs"
    count = 0
    try:
        count = max(0, int(data.get(key, 0) or 0))
    except Exception:
        count = 0
    return json.dumps({"ok": True, "count": count})


def getgcprepare(body):
    runner = listener.get("runner")
    if runner is None or not runner.usable() or runner.root is None:
        return json.dumps({"ok": False, "count": 0, "reason": "no memory access"})
    include_tables = bool(body.get("tables", False))
    seen = set()
    count = 0
    first = True
    while True:
        _gc_cooperate()
        session = gcpause(runner)
        if not session.start(0.02 if first else 0.0):
            return json.dumps({"ok": False, "count": 0, "reason": "the Luau collector is unavailable"})
        first = False
        values = []
        progressed = False
        problem = ""
        try:
            values, progressed = _gc_collect_chunk(runner, seen, include_tables)
        except Exception as issue:
            problem = str(issue)
        finally:
            session.finish()
        if problem:
            return json.dumps({"ok": False, "count": count, "reason": problem})
        count += len(values)
        if not progressed:
            break
    gchintsave(include_tables, count)
    return json.dumps({"ok": True, "count": count})


def getgcfill(body):
    runner = listener.get("runner")
    if runner is None or not runner.usable() or runner.root is None:
        return json.dumps({"ok": False, "filled": 0, "reason": "no memory access"})
    token = body.get("token", "")
    if not isinstance(token, str) or not token:
        return json.dumps({"ok": False, "filled": 0, "reason": "missing marker"})
    include_tables = bool(body.get("tables", False))
    wantcapacity = body.get("capacity", 0)
    try:
        wantcapacity = int(wantcapacity)
    except Exception:
        wantcapacity = 0
    holder = None
    try:
        channels = []
        def capture(found, vm, guard):
            channels.extend(found)
            return "1"
        luastate._debug_run(runner.mem, runner.root, runner.offs, {"token": token, "capacities": [wantcapacity]}, 1, capture)
        if channels:
            holder = channels[0]
    except Exception:
        holder = None
    if holder is None:
        return json.dumps({"ok": False, "filled": 0, "reason": "result table was not found"})
    array = holder.get("array", 0)
    capacity = holder.get("size", 0)
    if not _gc_ptr_valid(array):
        return json.dumps({"ok": False, "filled": 0, "reason": "result table was not found"})
    seen = set()
    total = 0
    first = True
    while True:
        _gc_cooperate()
        session = gcpause(runner)
        if not session.start(0.02 if first else 0.0):
            return json.dumps({"ok": False, "filled": 0, "reason": "the Luau collector is unavailable"})
        first = False
        values = []
        progressed = False
        problem = ""
        write_error = ""
        start_index = total
        try:
            values, progressed = _gc_collect_chunk(runner, seen, include_tables)
            if values:
                total += len(values)
                if total <= capacity:
                    blob = bytearray(len(values) * 16)
                    for index, (address, tag) in enumerate(values):
                        struct.pack_into("<QII", blob, index * 16, address, 0, tag)
                    base = array + start_index * 16
                    offset = 0
                    while offset < len(blob):
                        chunk = bytes(blob[offset:offset + 65536])
                        if not runner.mem.writebytes(base + offset, chunk):
                            write_error = "could not write results"
                            break
                        offset += 65536
        except Exception as issue:
            problem = str(issue)
        finally:
            session.finish()
        if problem:
            return json.dumps({"ok": False, "filled": 0, "reason": problem})
        if write_error:
            return json.dumps({"ok": False, "filled": start_index + offset // 16, "reason": write_error})
        if not progressed:
            break
    if total > capacity:
        return json.dumps({"ok": False, "filled": 0, "need": total, "reason": "result table is too small"})
    gchintsave(include_tables, total)
    return json.dumps({"ok": True, "filled": total})


def debug_call(operation, body):
    if not isinstance(body, dict):
        raise ValueError("debug: invalid request")
    runner = listener.get("runner")
    if runner is None or not runner.usable() or runner.root is None:
        raise ValueError("debug: the bridge is not attached")
    mem = runner.mem
    root = runner.root
    offs = runner.offs
    if mem is None or not mem.valid() or not getattr(root, "addr", 0):
        raise ValueError("debug: the bridge is not attached")
    _gc_enter_debug()
    try:
        with gc_collect_lock:
            try:
                return operation(mem, root, offs, body)
            except ValueError:
                raise
            except Exception as problem:
                raise ValueError("debug: " + str(problem)) from problem
    finally:
        _gc_leave_debug()


class workspace:
    def __init__(self, root=None):
        self.root = os.path.abspath(root or paths.workspacedir())
        os.makedirs(self.root, exist_ok=True)

    def resolve(self, path):
        if not isinstance(path, str):
            raise denied("path must be a string")
        if "\x00" in path:
            raise denied("invalid path: embedded null byte")
        text = path.replace("\\", "/").strip()
        if text.startswith("/") or text.startswith("~") or text.startswith(".."):
            raise denied("paths must stay inside the workspace")
        parts = []
        for piece in text.split("/"):
            if not piece or piece == ".":
                continue
            if piece == "..":
                raise denied("paths must stay inside the workspace")
            if ":" in piece:
                raise denied("drive letters are not allowed")
            parts.append(piece)
        target = os.path.abspath(os.path.join(self.root, *parts)) if parts else self.root
        if target != self.root and not target.startswith(self.root + os.sep):
            raise denied("paths must stay inside the workspace")
        realroot = os.path.normcase(os.path.realpath(self.root))
        realtarget = os.path.normcase(os.path.realpath(target))
        try:
            contained = os.path.commonpath((realroot, realtarget)) == realroot
        except ValueError:
            contained = False
        if not contained:
            raise denied("paths must stay inside the workspace")
        return target

    def relative(self, target):
        try:
            piece = os.path.relpath(target, self.root)
        except ValueError:
            return os.path.basename(target)
        return piece.replace(os.sep, "/")

    def blocked(self, target):
        name = os.path.basename(target).rstrip(" .").lower()
        return any(name.endswith(extension) for extension in blockedextensions)

    def readfile(self, path):
        target = self.resolve(path)
        if not os.path.isfile(target):
            raise denied("no such file: " + str(path))
        with open(target, "rb") as handle:
            return handle.read()

    def writefile(self, path, data):
        target = self.resolve(path)
        if self.blocked(target):
            raise denied("extension is blocked: " + str(path))
        parent = os.path.dirname(target)
        payload = data.encode("utf-8") if isinstance(data, str) else bytes(data)
        if parent:
            os.makedirs(parent, exist_ok=True)
        target = self.resolve(path)
        with open(target, "wb") as handle:
            handle.write(payload)
        return True

    def appendfile(self, path, data):
        target = self.resolve(path)
        if self.blocked(target):
            raise denied("extension is blocked: " + str(path))
        parent = os.path.dirname(target)
        if parent and not os.path.isdir(parent):
            raise denied("the parent folder does not exist: " + str(path))
        payload = data.encode("utf-8") if isinstance(data, str) else bytes(data)
        with open(target, "ab") as handle:
            handle.write(payload)
        return True

    def isfile(self, path):
        try:
            return os.path.isfile(self.resolve(path))
        except denied:
            return False

    def isfolder(self, path):
        try:
            return os.path.isdir(self.resolve(path))
        except denied:
            return False

    def makefolder(self, path):
        target = self.resolve(path)
        if os.path.isfile(target):
            raise denied("a file already exists at " + str(path))
        os.makedirs(target, exist_ok=True)
        return True

    def delfile(self, path):
        target = self.resolve(path)
        if not os.path.isfile(target):
            raise denied("no such file: " + str(path))
        os.remove(target)
        return True

    def delfolder(self, path):
        target = self.resolve(path)
        if target == self.root:
            raise denied("cannot delete the workspace root")
        if not os.path.isdir(target):
            raise denied("no such folder: " + str(path))
        shutil.rmtree(target)
        return True

    def listfiles(self, path, recursive=False):
        target = self.resolve(path)
        if not os.path.isdir(target):
            raise denied("no such folder: " + str(path))
        if not recursive:
            return sorted(self.relative(os.path.join(target, name)) for name in os.listdir(target))
        result = []
        for root, dirs, files in os.walk(target):
            for name in dirs + files:
                result.append(self.relative(os.path.join(root, name)))
        return sorted(result)

    def contentdir(self):
        override = os.environ.get("SOBER_CONTENT_DIR", "")
        if override and os.path.isdir(override):
            return override
        root = os.path.expanduser(os.path.join("~", ".var", "app", "org.vinegarhq.Sober", "data", "sober", "assets"))
        for name in ("content", "ExtraContent"):
            candidate = os.path.join(root, name)
            if os.path.isdir(candidate):
                return candidate
        return None

    def getcustomasset(self, path, pid=0):
        target = self.resolve(path)
        if not os.path.isfile(target):
            raise denied("no such file: " + str(path))
        content = self.contentdir()
        if content is None:
            raise denied("could not find the roblox content directory")
        with open(target, "rb") as handle:
            payload = handle.read()
        name = hashlib.sha1(payload).hexdigest() + (os.path.splitext(target)[1] or "")
        destination = os.path.join(content, name)
        if not (os.path.isfile(destination) and os.path.getsize(destination) == len(payload)):
            temporary = destination + ".tmp"
            with open(temporary, "wb") as handle:
                handle.write(payload)
            os.replace(temporary, destination)
        return "rbxasset://" + name

    def writecustomasset(self, path, data, pid=0):
        self.writefile(path, data)
        return self.getcustomasset(path, pid)

vault = workspace()

wsguid = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
wsmaxframe = 64 * 1024 * 1024
wsmaxpending = 32 * 1024 * 1024
wsclients = {}
wslock = threading.Lock()
wsnextid = [1]


class wsclient:
    def __init__(self, sock):
        self.sock = sock
        self.buffer = bytearray()
        self.pending = bytearray()
        self.pendinglock = threading.Lock()
        self.sendlock = threading.Lock()
        self.closing = threading.Event()
        self.reader = None
        self.closesent = False

    def record(self, kind, data):
        if isinstance(data, str):
            data = data.encode("utf-8", "replace")
        with self.pendinglock:
            self.pending += ("%d\n%d\n" % (kind, len(data))).encode("ascii") + data
            if len(self.pending) > wsmaxpending:
                self.closing.set()

    def drain(self):
        with self.pendinglock:
            data = bytes(self.pending)
            self.pending.clear()
            return data

    def fill(self, count):
        while len(self.buffer) < count:
            if self.closing.is_set() and not self.buffer:
                raise ConnectionError("websocket is closing")
            chunk = self.sock.recv(65536)
            if not chunk:
                self.buffer = bytearray()
                raise ConnectionError("websocket closed by the peer")
            self.buffer += chunk

    def readexactly(self, count):
        self.fill(count)
        data = bytes(self.buffer[:count])
        del self.buffer[:count]
        return data

    def readline(self, limit=65536):
        while True:
            index = self.buffer.find(b"\n")
            if index >= 0:
                line = bytes(self.buffer[:index + 1])
                del self.buffer[:index + 1]
                return line
            if len(self.buffer) > limit:
                raise ValueError("websocket handshake header is too large")
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("websocket closed during the handshake")
            self.buffer += chunk

    def sendframe(self, opcode, payload):
        if isinstance(payload, str):
            payload = payload.encode("utf-8")
        header = bytearray([0x80 | opcode])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length <= 0xFFFF:
            header.append(0x80 | 126)
            header += struct.pack(">H", length)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", length)
        mask = os.urandom(4)
        masked = bytes(byte ^ mask[index % 4] for index, byte in enumerate(payload))
        with self.sendlock:
            self.sock.sendall(bytes(header) + mask + masked)

    def sendclose(self, payload=b"\x03\xe8"):
        if self.closesent:
            return
        self.closesent = True
        try:
            self.sendframe(8, payload)
        except OSError:
            pass

    def shutdownsock(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass

    def run(self):
        message = bytearray()
        messagebinary = False
        assembling = False
        try:
            while not self.closing.is_set():
                head = self.readexactly(2)
                fin = head[0] & 0x80
                opcode = head[0] & 0x0F
                masked = head[1] & 0x80
                length = head[1] & 0x7F
                if length == 126:
                    length = struct.unpack(">H", self.readexactly(2))[0]
                elif length == 127:
                    length = struct.unpack(">Q", self.readexactly(8))[0]
                if length > wsmaxframe:
                    raise ValueError("websocket frame is too large")
                maskkey = self.readexactly(4) if masked else None
                payload = self.readexactly(length) if length else b""
                if maskkey:
                    payload = bytes(byte ^ maskkey[index % 4] for index, byte in enumerate(payload))
                if opcode == 9:
                    self.sendframe(10, payload)
                elif opcode == 8:
                    self.sendclose(payload)
                    self.record(3, b"")
                    return
                elif opcode in (0, 1, 2):
                    if opcode != 0:
                        assembling = True
                        message = bytearray(payload)
                        messagebinary = opcode == 2
                    else:
                        message += payload
                    if fin:
                        self.record(2 if messagebinary else 1, bytes(message))
                        message = bytearray()
                        assembling = False
                elif self.closing.is_set():
                    return
                if self.closing.is_set():
                    return
                if assembling and len(message) > wsmaxframe:
                    raise ValueError("websocket message is too large")
        except Exception as problem:
            if not self.closing.is_set():
                self.record(4, "websocket read failed: " + str(problem))
                self.record(3, b"")
        finally:
            self.shutdownsock()

    def start(self):
        self.reader = threading.Thread(target=self.run, daemon=True)
        self.reader.start()


def wsopen(url):
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("ws", "wss"):
        raise ValueError("WebSocket.connect: a ws:// or wss:// url is expected")
    host = parts.hostname
    if not host:
        raise ValueError("WebSocket.connect: the url has no host")
    secure = parts.scheme == "wss"
    port = parts.port or (443 if secure else 80)
    path = parts.path or "/"
    if parts.query:
        path += "?" + parts.query
    key = base64.b64encode(os.urandom(16)).decode("ascii")
    sock = socket.create_connection((host, port), timeout=30)
    client = None
    try:
        if secure:
            sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
        client = wsclient(sock)
        hostheader = parts.netloc or host
        request = (
            "GET %s HTTP/1.1\r\n"
            "Host: %s\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            "Sec-WebSocket-Key: %s\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "User-Agent: BetterIncognito/3.0\r\n\r\n" % (path, hostheader, key)
        )
        sock.sendall(request.encode("ascii"))
        statusline = client.readline().decode("iso-8859-1", "replace").strip()
        headers = {}
        while True:
            line = client.readline().decode("iso-8859-1", "replace")
            if line in ("\r\n", "\n", ""):
                break
            name, _, value = line.partition(":")
            headers[name.strip().lower()] = value.strip()
        if " 101" not in statusline:
            raise ValueError("WebSocket.connect: " + url + " refused the upgrade (" + statusline + ")")
        expected = base64.b64encode(hashlib.sha1((key + wsguid).encode("ascii")).digest()).decode("ascii")
        if headers.get("sec-websocket-accept") != expected:
            raise ValueError("WebSocket.connect: " + url + " gave a bad handshake")
        sock.settimeout(None)
        client.start()
        return client
    except Exception:
        if client is not None:
            client.closing.set()
            client.shutdownsock()
        else:
            try:
                sock.close()
            except OSError:
                pass
        raise


def wsfind(clientid):
    with wslock:
        return wsclients.get(clientid)


def wsdrop(clientid):
    with wslock:
        client = wsclients.pop(clientid, None)
    if client is None:
        return False
    client.closing.set()
    client.sendclose()
    client.shutdownsock()
    reader = client.reader
    if reader is not None and reader is not threading.current_thread():
        reader.join(timeout=2)
    return True


def wscloseall():
    with wslock:
        ids = list(wsclients.keys())
    for clientid in ids:
        wsdrop(clientid)

allowedmethods = ("GET", "HEAD", "POST", "PUT", "DELETE", "OPTIONS", "PATCH")
useragent = "BetterIncognito/3.0"

_tls_local = threading.local()


def _get_http_conn(scheme, netloc):
    pool = getattr(_tls_local, "conns", None)
    if pool is None:
        pool = {}
        _tls_local.conns = pool
    key = (scheme, netloc)
    conn = pool.get(key)
    if conn is not None:
        return conn, pool, key
    import http.client
    if scheme == "https":
        conn = http.client.HTTPSConnection(netloc, timeout=60)
    else:
        conn = http.client.HTTPConnection(netloc, timeout=60)
    pool[key] = conn
    return conn, pool, key


def sendrequest(payload):
    url = payload.get("url", "")
    if not isinstance(url, str) or not url:
        return ({"Success": False, "Body": "a Url is required", "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)

    method = str(payload.get("method", "GET")).upper()
    if method not in allowedmethods:
        return ({"Success": False, "Body": "unsupported method: " + method, "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)

    headers = {}
    for key, value in (payload.get("headers") or {}).items():
        headers[str(key)] = str(value)

    cookies = payload.get("cookies") or {}
    if cookies:
        joined = "; ".join("%s=%s" % (key, value) for key, value in cookies.items())
        existing = headers.get("Cookie") or headers.get("cookie")
        headers["Cookie"] = (existing + "; " + joined) if existing else joined

    if not any(name.lower() == "user-agent" for name in headers):
        headers["User-Agent"] = "Roblox/WinInet" if payload.get("httpget") else useragent

    if payload.get("nocache"):
        headers["Cache-Control"] = "no-cache"
        headers["Pragma"] = "no-cache"

    body = payload.get("body", "")
    encoded = body.encode("utf-8") if isinstance(body, str) and body else None
    if encoded is not None and method in ("GET", "HEAD"):
        if not any(name.lower() == "content-type" for name in headers):
            headers["Content-Type"] = "application/x-www-form-urlencoded"

    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme in ("http", "https") and parsed.netloc:
        target_path = (parsed.path or "/") + (("?" + parsed.query) if parsed.query else "")
        for attempt in range(2):
            conn, pool, key = _get_http_conn(parsed.scheme, parsed.netloc)
            try:
                conn.request(method, target_path, body=encoded, headers=headers)
                resp = conn.getresponse()
                raw = resp.read()
                status = resp.status
                reason = resp.reason or ""
                resp_headers = dict(resp.getheaders())
                if 300 <= status < 400 and resp.getheader("Location"):
                    break
                if resp_headers.get("Content-Encoding", "").lower() == "gzip" or resp_headers.get("content-encoding", "").lower() == "gzip":
                    import gzip as _gzip
                    raw = _gzip.decompress(raw)
                return ({
                    "Success": 200 <= status < 400,
                    "Body": base64.b64encode(raw).decode("ascii"),
                    "StatusCode": status,
                    "StatusMessage": reason,
                    "Headers": resp_headers,
                }, False)
            except Exception:
                pool.pop(key, None)
                try:
                    conn.close()
                except Exception:
                    pass
                if attempt == 1:
                    break

    try:
        requested = urllib.request.Request(url, data=encoded, headers=headers, method=method)
        with urllib.request.urlopen(requested, timeout=30) as response:
            raw = response.read()
            if response.headers.get("Content-Encoding", "").lower() == "gzip":
                import gzip as _gzip
                raw = _gzip.decompress(raw)
            text = base64.b64encode(raw).decode("ascii")
            answer = {
                "Success": 200 <= response.status < 400,
                "Body": text,
                "StatusCode": response.status,
                "StatusMessage": response.reason or "",
                "Headers": dict(response.headers.items()),
            }
            return (answer, False)
    except urllib.error.HTTPError as problem:
        raw = problem.read()
        text = base64.b64encode(raw).decode("ascii")
        answer = {
            "Success": False,
            "Body": text,
            "StatusCode": problem.code,
            "StatusMessage": problem.reason or "",
            "Headers": dict(problem.headers.items()) if problem.headers else {},
        }
        return (answer, False)
    except urllib.error.URLError as problem:
        return ({"Success": False, "Body": str(problem.reason), "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)
    except Exception as problem:
        return ({"Success": False, "Body": str(problem), "StatusCode": 0,
                 "StatusMessage": "", "Headers": {}}, True)

def cryptrandom(size):
    if isinstance(size, bool) or not isinstance(size, int) or size < 0 or size > 1048576:
        raise denied("crypt.random: invalid size")
    return base64.b64encode(secrets.token_bytes(size)).decode("ascii")

_cached_hwid = None


def gethwid():
    global _cached_hwid
    if _cached_hwid is not None:
        return _cached_hwid
    import platform
    import uuid

    machine_id = ""
    for path in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
        try:
            with open(path, "r", encoding="utf-8") as handle:
                machine_id = handle.read().strip()
            if machine_id:
                break
        except OSError:
            continue
    if not machine_id:
        try:
            machine_id = str(uuid.getnode())
        except Exception:
            machine_id = platform.node()
    seed = str(machine_id) + "|" + platform.node() + "|" + platform.system() + "|" + platform.machine()
    _cached_hwid = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    return _cached_hwid
def regexescape(text):
    import re

    return re.escape(str(text))


def regexmatch(pattern, text):
    import json
    import re

    try:
        match = re.search(pattern, str(text))
    except re.error as problem:
        raise denied("regex: " + str(problem))
    if match is None:
        return json.dumps({"captures": None})
    captures = [match.group(0)]
    for group in match.groups():
        captures.append(group if group is not None else "")
    return json.dumps({"captures": captures})


def regexreplace(pattern, text, replacement):
    import re

    try:
        return re.sub(pattern, replacement, str(text))
    except re.error as problem:
        raise denied("regex: " + str(problem))


def getclipboard():
    commands = []
    if os.environ.get("WAYLAND_DISPLAY"):
        commands.append(["wl-paste", "-n"])
    commands.append(["xclip", "-selection", "clipboard", "-o"])
    commands.append(["xsel", "--clipboard", "--output"])
    for command in commands:
        if shutil.which(command[0]) is None:
            continue
        try:
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
        except Exception:
            continue
        if result.returncode == 0:
            return result.stdout.decode("utf-8", "replace")
    return ""

def renamefile(oldpath, newpath):
    oldtarget = vault.resolve(oldpath)
    if not os.path.isfile(oldtarget):
        raise denied("no such file: " + str(oldpath))
    if "/" not in str(newpath) and "\\" not in str(newpath):
        newtarget = os.path.join(os.path.dirname(oldtarget), str(newpath))
    else:
        newtarget = vault.resolve(newpath)
    if vault.blocked(newtarget):
        raise denied("extension is blocked: " + str(newpath))
    parent = os.path.dirname(newtarget)
    if parent and not os.path.isdir(parent):
        raise denied("the parent folder does not exist: " + str(newpath))
    os.replace(oldtarget, newtarget)
    return "ok"


def movefile(oldpath, newpath):
    oldtarget = vault.resolve(oldpath)
    newtarget = vault.resolve(newpath)
    if not os.path.isfile(oldtarget):
        raise denied("no such file: " + str(oldpath))
    if vault.blocked(newtarget):
        raise denied("extension is blocked: " + str(newpath))
    parent = os.path.dirname(newtarget)
    if parent and not os.path.isdir(parent):
        raise denied("the parent folder does not exist: " + str(newpath))
    os.replace(oldtarget, newtarget)
    return "ok"


def messagebox(text, caption, kind):
    try:
        kind = int(kind)
    except Exception:
        kind = 0
    title = str(caption or "")
    message = str(text or "")
    command = None
    mapping = {0: "1"}
    if shutil.which("kdialog"):
        if kind == 1:
            command = ["kdialog", "--title", title, "--warningcontinuecancel", message]
            mapping = {0: "1", 1: "2"}
        elif kind == 2:
            command = ["kdialog", "--title", title, "--yesno", message]
            mapping = {0: "6", 1: "7"}
        elif kind == 3:
            command = ["kdialog", "--title", title, "--warningyesnocancel", message]
            mapping = {0: "6", 1: "7", 2: "2"}
        elif kind == 16:
            command = ["kdialog", "--title", title, "--error", message]
        elif kind == 48:
            command = ["kdialog", "--title", title, "--warning", message]
        else:
            command = ["kdialog", "--title", title, "--msgbox", message]
    elif shutil.which("zenity"):
        if kind == 2:
            command = ["zenity", "--question", "--title", title, "--text", message]
            mapping = {0: "6", 1: "7"}
        elif kind == 48 or kind == 16:
            command = ["zenity", "--warning", "--title", title, "--text", message]
        else:
            command = ["zenity", "--info", "--title", title, "--text", message]
    if command is None:
        print(message)
        return "1"
    try:
        result = subprocess.run(command)
    except Exception as problem:
        raise denied("messagebox: " + str(problem))
    return mapping.get(result.returncode, str(result.returncode))

_msgbox_lock = threading.Lock()
_msgbox_active = {}


def _run_custom_messagebox(payload):
    box_id = str(payload.get("id") or "")
    title = str(payload.get("title") or "BetterIncognito")
    text = str(payload.get("text") or "")
    buttons = payload.get("buttons") or ["OK"]
    if not isinstance(buttons, list) or not buttons:
        buttons = ["OK"]
    buttons = [str(item) for item in buttons[:16]]
    icon_id = int(payload.get("icon") or 0)
    duration_ms = max(0, min(86400000, int(payload.get("duration_ms") or 0)))

    state = {"process": None, "close_requested": False}
    with _msgbox_lock:
        existing = _msgbox_active.get(box_id)
        if existing and existing.get("close_requested"):
            _msgbox_active.pop(box_id, None)
            return "ForceClosed"
        if box_id:
            _msgbox_active[box_id] = state

    helper = r"""
import json
import sys
import tkinter as tk

payload = json.loads(sys.stdin.read())
title = payload.get("title") or "BetterIncognito"
text = payload.get("text") or ""
buttons = payload.get("buttons") or ["OK"]
icon_id = int(payload.get("icon") or 0)
duration_ms = int(payload.get("duration_ms") or 0)
choice = {"value": None}

root = tk.Tk()
root.title(title)
root.configure(bg="#202124")
root.resizable(False, False)
root.attributes("-topmost", True)


def finish(value):
    if choice["value"] is None:
        choice["value"] = value
    try:
        root.destroy()
    except Exception:
        pass


body = tk.Frame(root, bg="#202124", padx=18, pady=16)
body.pack(fill="both", expand=True)
icons = {1: "\u2715", 2: "?", 3: "!", 4: "i"}
if icon_id in icons:
    tk.Label(body, text=icons[icon_id], bg="#202124", fg="#e2e2e2",
             font=("Sans", 20, "bold"), padx=10).grid(row=0, column=0, sticky="n")
message = tk.Label(body, text=text, bg="#202124", fg="#e2e2e2",
                   font=("Sans", 10), justify="left", wraplength=420, anchor="w")
message.grid(row=0, column=1, sticky="w")
row = tk.Frame(body, bg="#202124")
row.grid(row=1, column=0, columnspan=2, pady=(16, 0))
created = []
for index, label in enumerate(buttons):
    button = tk.Button(row, text=label, width=10, command=lambda value=label: finish(value))
    button.grid(row=0, column=index, padx=4)
    created.append(button)
if created:
    created[0].focus_set()
root.protocol("WM_DELETE_WINDOW", lambda: finish("Closed"))
root.bind("<Escape>", lambda event: finish("Closed"))
if duration_ms:
    root.after(duration_ms, lambda: finish("TimedOut"))
root.update_idletasks()
width = max(root.winfo_reqwidth(), 320)
height = root.winfo_reqheight()
x = (root.winfo_screenwidth() - width) // 2
y = (root.winfo_screenheight() - height) // 2
root.geometry("%dx%d+%d+%d" % (width, height, x, y))
root.mainloop()
print(json.dumps({"choice": choice["value"] or "Closed"}))
"""
    try:
        process = subprocess.Popen(
            [sys.executable, "-c", helper],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        with _msgbox_lock:
            state["process"] = process
            requested = state["close_requested"]
        try:
            process.stdin.write(json.dumps({
                "id": box_id,
                "title": title,
                "text": text,
                "buttons": buttons,
                "icon": icon_id,
                "duration_ms": duration_ms,
            }))
            process.stdin.close()
        except Exception:
            pass
        if requested:
            try:
                process.terminate()
            except Exception:
                pass
        raw = process.stdout.read() if process.stdout else ""
        try:
            process.wait(timeout=5)
        except Exception:
            try:
                process.kill()
            except Exception:
                pass
        with _msgbox_lock:
            forced = state["close_requested"]
        if forced:
            return "ForceClosed"
        try:
            result = json.loads(raw or "{}")
            value = result.get("choice")
            if isinstance(value, str) and value:
                return value
        except Exception:
            pass
        return "Closed"
    except Exception:
        return "InternalError"
    finally:
        with _msgbox_lock:
            _msgbox_active.pop(box_id, None)


def close_custom_messagebox(payload):
    box_id = str(payload.get("id") or "")
    with _msgbox_lock:
        state = _msgbox_active.get(box_id)
        if state is None:
            _msgbox_active[box_id] = {"close_requested": True, "process": None}
            return "ok"
        state["close_requested"] = True
        process = state.get("process")
    if process is not None:
        try:
            process.terminate()
        except Exception:
            pass
    return "ok"

def setclipboard(text):
    if not isinstance(text, str) or not text:
        raise denied("setclipboard: expected a string")
    commands = []
    if os.environ.get("WAYLAND_DISPLAY"):
        commands.append(["wl-copy"])
    commands.append(["xclip", "-selection", "clipboard"])
    commands.append(["xsel", "--clipboard", "--input"])
    problem = "no clipboard tool found"
    for command in commands:
        if shutil.which(command[0]) is None:
            continue
        try:
            result = subprocess.run(
                command,
                input=text.encode("utf-8"),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
        except Exception as issue:
            problem = str(issue)
            continue
        if result.returncode == 0:
            return "ok"
        problem = "exit " + str(result.returncode)
    raise denied("setclipboard: clipboard unavailable (" + problem + ")")
rconsolevisible = False


def _console_instance():
    try:
        from .ui.interface import BetterIncognitoInterface
    except Exception:
        return None
    return getattr(BetterIncognitoInterface, "instance", None)


def rconsolecreate():
    global rconsolevisible
    rconsolevisible = True
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleCreate()
        except Exception:
            pass
    return "ok"


def rconsoledestroy():
    global rconsolevisible
    rconsolevisible = False
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleDestroy()
        except Exception:
            pass
    return "ok"


def rconsoleshow():
    global rconsolevisible
    rconsolevisible = True
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleShow()
        except Exception:
            pass
    return "ok"


def rconsolehidden():
    instance = _console_instance()
    if instance is None:
        return not rconsolevisible
    try:
        return bool(instance.interface_api.RConsoleHidden())
    except Exception:
        return not rconsolevisible


def rconsolehide():
    global rconsolevisible
    rconsolevisible = False
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleHide()
        except Exception:
            pass
    return "ok"


def rconsoleprint(text, kind="output"):
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsolePrint(str(text), kind)
        except Exception:
            pass
    return "ok"


def consolelogs(entries):
    instance = _console_instance()
    if instance is not None and isinstance(entries, list):
        try:
            instance.interface_api.ConsoleLogs(entries)
        except Exception:
            pass
    return "ok"


def rconsolesettitle(title):
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleSetTitle(str(title))
        except Exception:
            pass
    return "ok"


def rconsoleinput(body):
    instance = _console_instance()
    if instance is None:
        raise denied("rconsoleinput: RConsole UI unavailable")
    api = instance.interface_api
    operation = body.get("operation")
    if operation == "start":
        return api.RConsoleInputStart()
    if operation == "poll":
        return json.dumps(api.RConsoleInputPoll(body.get("id", "")))
    raise denied("rconsoleinput: invalid operation")


def rconsoleclear():
    instance = _console_instance()
    if instance is not None:
        try:
            instance.interface_api.RConsoleClear()
        except Exception:
            pass
    return "ok"


def fpscap_address(runner):
    mem = getattr(runner, "mem", None)
    offs = getattr(runner, "offs", None)
    if mem is None or offs is None:
        raise ValueError("the bridge has no memory access")
    pointer = offs.get("TaskScheduler.Pointer")
    offset = offs.get("TaskScheduler.MaxFPS")
    if not pointer or not offset:
        raise ValueError("the taskscheduler offsets are missing")
    base = getattr(mem, "base", 0) or 0
    scheduler = mem.readptr(base + pointer) if base else 0
    if not scheduler:
        raise ValueError("the taskscheduler is not ready")
    return scheduler + offset


def getfpscap():
    runner = listener.get("runner")
    if runner is None:
        raise ValueError("the bridge has no memory access")
    address = fpscap_address(runner)
    raw = runner.mem.readbytes(address, 8)
    if len(raw) < 8:
        raise ValueError("the fps cap is not readable")
    delay = struct.unpack("<d", raw)[0]
    if not math.isfinite(delay) or delay <= 0:
        return "0"
    fps = 1.0 / delay
    if not math.isfinite(fps):
        return "0"
    rounded = round(fps)
    if abs(fps - rounded) < 1e-6:
        return str(int(rounded))
    return str(fps)


def setfpscap(fps):
    runner = listener.get("runner")
    if runner is None:
        raise ValueError("the bridge has no memory access")
    if isinstance(fps, bool) or not isinstance(fps, (int, float)):
        raise ValueError("setfpscap: expected a number")
    fps = float(fps)
    if not math.isfinite(fps) or fps < 0:
        raise ValueError("setfpscap: expected a non-negative finite number")
    address = fpscap_address(runner)
    delay = 1.0 / fps if fps > 0 else 0.0
    if not runner.mem.writebytes(address, struct.pack("<d", delay)):
        raise ValueError("the fps cap could not be written")
    return "ok"


routes = {
    "readfile": lambda body: base64.b64encode(vault.readfile(body.get("path", ""))).decode("ascii"),
    "writefile": lambda body: "ok" if vault.writefile(body.get("path", ""), base64.b64decode(body.get("data", "")) if body.get("encoding") == "base64" else body.get("data", "")) else "fail",
    "appendfile": lambda body: "ok" if vault.appendfile(body.get("path", ""), base64.b64decode(body.get("data", "")) if body.get("encoding") == "base64" else body.get("data", "")) else "fail",
    "isfile": lambda body: "true" if vault.isfile(body.get("path", "")) else "false",
    "isfolder": lambda body: "true" if vault.isfolder(body.get("path", "")) else "false",
    "makefolder": lambda body: "ok" if vault.makefolder(body.get("path", "")) else "fail",
    "delfile": lambda body: "ok" if vault.delfile(body.get("path", "")) else "fail",
    "delfolder": lambda body: "ok" if vault.delfolder(body.get("path", "")) else "fail",
    "listfiles": lambda body: "\n".join(vault.listfiles(body.get("path", ""), bool(body.get("recursive", False)))),
    "getcustomasset": lambda body: vault.getcustomasset(body.get("path", "")),
    "writecustomasset": lambda body: vault.writecustomasset(body.get("path", ""), base64.b64decode(body.get("data", "")) if body.get("encoding") == "base64" else body.get("data", "")),
    "request": lambda body: json.dumps(sendrequest(body)[0]),
    "setclipboard": lambda body: setclipboard(body.get("text", "")),
    "getclipboard": lambda body: getclipboard(),
    "messagebox": lambda body: messagebox(body.get("text", ""), body.get("caption", ""), body.get("kind", 0)),
    "messagebox_custom": lambda body: _run_custom_messagebox(body),
    "messagebox_close": lambda body: close_custom_messagebox(body),
    "crypt_random": lambda body: cryptrandom(body.get("size", 0)),
    "gethwid": lambda body: gethwid(),
    "renamefile": lambda body: renamefile(body.get("old", ""), body.get("new", "")),
    "movefile": lambda body: movefile(body.get("old", ""), body.get("new", "")),
    "regex_escape": lambda body: regexescape(body.get("text", "")),
    "regex_match": lambda body: regexmatch(body.get("pattern", ""), body.get("text", "")),
    "regex_replace": lambda body: regexreplace(body.get("pattern", ""), body.get("text", ""), body.get("replacement", "")),
    "rconsolecreate": lambda body: rconsolecreate(),
    "rconsoledestroy": lambda body: rconsoledestroy(),
    "rconsoleshow": lambda body: rconsoleshow(),
    "rconsolehide": lambda body: rconsolehide(),
    "rconsolehidden": lambda body: "true" if rconsolehidden() else "false",
    "rconsoleprint": lambda body: rconsoleprint(body.get("text", "")),
    "rconsoleinfo": lambda body: rconsoleprint(body.get("text", ""), "info"),
    "rconsolewarn": lambda body: rconsoleprint(body.get("text", ""), "warning"),
    "rconsoleerr": lambda body: rconsoleprint(body.get("text", ""), "error"),
    "rconsoleerror": lambda body: rconsoleprint(body.get("text", ""), "error"),
    "rconsolesettitle": lambda body: rconsolesettitle(body.get("title", "")),
    "rconsoleclear": lambda body: rconsoleclear(),
    "consolelogs": lambda body: consolelogs(body.get("entries", [])),
    "rconsoleinput": rconsoleinput,
    "queue_on_teleport": lambda body: queue_teleport(body.get("script", "")),
    "clear_teleport_queue": lambda body: clear_teleport_queue(),
    "gc_instances_init": lambda body: gc_instances_init(body),
    "gc_instances_batch": lambda body: gc_instances_batch(body),
    "getgc_prepare": lambda body: getgcprepare(body),
    "getgc_fill": lambda body: getgcfill(body),
    "gchint": lambda body: gchint(body),
    "debug_nups": lambda body: debug_call(luastate.debug_nups, body),
    "debug_upvalue": lambda body: debug_call(luastate.debug_upvalue, body),
    "debug_upvalues": lambda body: debug_call(luastate.debug_upvalues, body),
    "debug_constants": lambda body: debug_call(luastate.debug_constants, body),
    "debug_constant": lambda body: debug_call(luastate.debug_constant, body),
    "debug_proto": lambda body: debug_call(luastate.debug_proto, body),
    "debug_stack": lambda body: debug_call(luastate.debug_stack, body),
    "debug_source": lambda body: debug_call(luastate.debug_source, body),
    "debug_bytecode": lambda body: debug_call(luastate.functionbytecode, body),
    "debug_hash": lambda body: debug_call(luastate.functionhash, body),
    "debug_setinfo": lambda body: debug_call(luastate.debug_setinfo, body),
    "rawmt_get": lambda body: debug_call(luastate.rawmt_get, body),
    "rawmt_set": lambda body: debug_call(luastate.rawmt_set, body),
    "getfpscap": lambda body: getfpscap(),
    "setfpscap": lambda body: setfpscap(body.get("fps")),
    "rakpoll": lambda body: raknetpoll(body),
    "rakdecide": lambda body: raknetdecide(body),
    "rakinject": lambda body: rakinject(body),
    "raksend": lambda body: raknetsend(body),
    "rakreceive": lambda body: raknetreceive(body),
    "rakstats": lambda body: raknetstats(body),
}

class handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    disable_nagle_algorithm = True
    wbufsize = 65536
    timeout = 300

    def log_message(self, fmt, *args):
        return

    def log_request(self, *args):
        return

    def log_error(self, *args):
        return

    def send(self, code, payload, contenttype="text/plain"):
        body = payload if isinstance(payload, bytes) else str(payload).encode("utf-8")
        try:
            self.send_response(code)
            if code == 204:
                self.end_headers()
                return
            self.send_header("Content-Type", contenttype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except OSError:
            self.close_connection = True

    def runner(self):
        server = getattr(self, "server", None)
        owned = getattr(server, "runner", None) if server is not None else None
        if owned is not None:
            return owned
        return listener.get("runner")

    def doget(self):
        if self.path.startswith("/health"):
            runner = self.runner()
            holder = bool(runner is not None and runner.holderaddr())
            attached = False
            pid = 0
            if runner is not None:
                mem = getattr(runner, "mem", None)
                if mem is not None and mem.valid():
                    pid = getattr(mem, "pid", 0) or 0
                    base = getattr(mem, "base", 0) or 0
                    attached = bool(base and mem.readbytes(base, 2))
            self.send(200, json.dumps({
                "ok": True,
                "port": self.server.server_address[1] if self.server else port,
                "process": os.getpid(),
                "runner": id(runner) if runner is not None else 0,
                "listener": listener["active"],
                "generation": listener.get("generation", 0),
                "holder": holder,
                "attached": attached,
                "pid": pid,
                "stale": bool(pid and not attached),
            }), "application/json")
            return
        self.send(404, "not found")

    def dolisten(self, body):
        if not listener["active"]:
            self.send(503, "the listener is not running")
            return
        name = ""
        generation = ""
        query = self.path.split("?", 1)[1] if "?" in self.path else ""
        for pair in query.split("&"):
            if pair.startswith("c="):
                name = pair[2:]
            elif pair.startswith("g="):
                generation = pair[2:]
        if not name:
            self.send(400, "a module name is required")
            return
        if generation and generation != str(listener["generation"]):
            self.send(409, "stale")
            return
        item = queue.take(2.5)
        if item is None:
            self.send(204, "")
            return
        runner = self.runner()
        if runner is None:
            item.message = "the bridge has no memory access"
            item.done.set()
            queue.items.appendleft(item)
            self.send(503, item.message)
            return
        if not runner.holderaddr():
            item.message = "the listener holder is missing"
            item.done.set()
            queue.items.appendleft(item)
            self.send(503, item.message)
            return
        try:
            ok, detail = runner.fill(name, item.source)
        except Exception as problem:
            item.message = str(problem)
            item.done.set()
            queue.items.appendleft(item)
            self.send(500, item.message)
            return
        if not ok:
            item.message = str(detail)
            item.done.set()
            self.send(422, item.message)
            return
        item.ok = True
        self.send(200, "ok")
        item.done.set()

    def dochunk(self, body):
        runner = self.runner()
        if runner is None:
            self.send(503, "the bridge has no memory access")
            return
        if not runner.holderaddr():
            self.send(503, "the listener holder is missing")
            return
        query = self.path.split("?", 1)[1] if "?" in self.path else ""
        name = ""
        chunkname = ""
        for pair in query.split("&"):
            if pair.startswith("c="):
                name = urllib.parse.unquote(pair[2:])
            elif pair.startswith("n="):
                chunkname = urllib.parse.unquote(pair[2:])
        if not name:
            self.send(400, "a module name is required")
            return
        if not body:
            self.send(400, "empty script")
            return
        try:
            source = body.decode("utf-8")
        except UnicodeDecodeError:
            self.send(400, "the script is not valid utf-8")
            return
        if len(source) > 4 * 1024 * 1024:
            self.send(413, "script is too large")
            return
        ok, detail = runner.fill(name, source, chunkname)
        if not ok:
            self.send(422, str(detail))
            return
        self.send(200, "ok")

    def dows(self, name, body):
        if name == "ws_connect":
            url = body.decode("utf-8", "replace").strip()
            try:
                client = wsopen(url)
            except Exception as problem:
                text = str(problem)
                if not text.startswith("WebSocket.connect:"):
                    text = "WebSocket.connect: " + text
                self.send(500, text)
                return
            with wslock:
                clientid = str(wsnextid[0])
                wsnextid[0] += 1
                wsclients[clientid] = client
            self.send(200, clientid)
            return
        if name == "ws_send":
            separator = body.find(b"\n")
            if separator < 0:
                self.send(400, "ws_send: expected a connection id and data")
                return
            clientid = body[:separator].decode("ascii", "replace").strip()
            client = wsfind(clientid)
            if client is None or client.closing.is_set():
                self.send(404, "WebSocket: the connection is not open")
                return
            try:
                client.sendframe(1, body[separator + 1:])
            except OSError as problem:
                self.send(500, "ws_send: the frame was refused (" + str(problem) + ")")
                return
            self.send(200, "1")
            return
        clientid = body.decode("ascii", "replace").strip()
        if name == "ws_poll":
            client = wsfind(clientid)
            if client is None:
                self.send(404, "WebSocket: the connection is not open")
                return
            self.send(200, client.drain())
            return
        self.send(200, "1" if wsdrop(clientid) else "0")

    def dopost(self):
        try:
            length = max(0, int(self.headers.get("Content-Length") or 0))
        except ValueError:
            self.send(400, "invalid Content-Length")
            return
        body = self.rfile.read(length) if length else b""

        if self.path.startswith("/ls"):
            self.dolisten(body)
            return

        if self.path.startswith("/chunk"):
            self.dochunk(body)
            return

        if self.path.startswith("/execute"):
            try:
                source = body.decode("utf-8")
            except UnicodeDecodeError:
                self.send(400, "the script is not valid utf-8")
                return
            if not source.strip():
                self.send(400, "empty script")
                return
            queue.offer(source)
            self.send(200, "queued")
            return

        if self.path.startswith("/compile"):
            try:
                request = json.loads(body.decode("utf-8"))
                source = request.get("source", "")
                name = request.get("name", "")
            except ValueError:
                self.send(400, "bad request")
                return
            if not isinstance(source, str) or not source:
                self.send(400, "source is required")
                return
            if name:
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                ok, detail = runner.fill(name, source)
                if not ok:
                    self.send(422, str(detail))
                    return
                self.send(200, "ok")
                return
            raw = bytecode.compilewrapped(source, 2, 1)
            if not raw:
                self.send(422, bytecode.formaterror("", name))
                return
            blob = bytecode.buildblob(raw)
            if not blob:
                self.send(422, "sign failed")
                return
            self.send(200, blob, "application/octet-stream")
            return

        if self.path.startswith("/fs/"):
            name = self.path[4:].split("?")[0].strip("/")
            if name in ("ws_connect", "ws_send", "ws_poll", "ws_close"):
                self.dows(name, body)
                return
            if name in ("writefile", "appendfile", "writecustomasset") and "?" in self.path:
                from urllib.parse import unquote, parse_qs

                query = self.path.split("?", 1)[1]
                params = parse_qs(query)
                path = unquote(params.get("path", [""])[0])
                try:
                    if name == "writefile":
                        vault.writefile(path, body)
                    elif name == "writecustomasset":
                        self.send(200, vault.writecustomasset(path, body))
                        return
                    else:
                        vault.appendfile(path, body)
                    self.send(200, "ok")
                except denied as problem:
                    self.send(403, str(problem))
                except OSError as problem:
                    self.send(500, str(problem))
                return
            try:
                request = json.loads(body.decode("utf-8")) if body else {}
            except ValueError:
                self.send(400, "bad request")
                return
            if name == "getscriptbytecode":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.scriptbytecode(request)
                if failed:
                    self.send(404, "the script bytecode is not readable")
                    return
                self.send(200, text)
                return
            if name == "scriptstate":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.scriptstate(request)
                if failed:
                    self.send(404, text or "the script state is not readable")
                    return
                self.send(200, text)
                return
            if name == "fireclickdetector":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.fireclickdetector(request)
                if failed:
                    self.send(400, text or "the native call failed")
                    return
                self.send(200, text)
                return
            if name == "fireproximityprompt":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.fireproximityprompt(request)
                if failed:
                    self.send(400, text or "the native call failed")
                    return
                self.send(200, text)
                return
            if name == "firetouchinterest":
                runner = self.runner()
                if runner is None:
                    self.send(503, "the bridge has no memory access")
                    return
                text, failed = runner.firetouchinterest(request)
                if failed:
                    self.send(400, text or "the native call failed")
                    return
                self.send(200, text)
                return
            if name == "getcustomasset":
                runner = self.runner()
                pid = 0
                if runner is not None and getattr(runner, "mem", None) is not None:
                    pid = getattr(runner.mem, "pid", 0) or 0
                try:
                    self.send(200, vault.getcustomasset(request.get("path", ""), pid))
                except denied as problem:
                    self.send(403, str(problem))
                except OSError as problem:
                    self.send(500, str(problem))
                return
            action = routes.get(name)
            if action is None:
                self.send(404, "unknown filesystem call")
                return
            try:
                self.send(200, action(request))
            except denied as problem:
                self.send(403, str(problem))
            except ValueError as problem:
                self.send(400, str(problem))
            except OSError as problem:
                self.send(500, str(problem))
            return

        self.send(404, "not found")

    do_GET = doget
    do_POST = dopost

def strictbind(self):
    exclusive = getattr(socket, "SO_EXCLUSIVEADDRUSE", None)
    if exclusive is not None:
        self.socket.setsockopt(socket.SOL_SOCKET, exclusive, 1)
    else:
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    ThreadingHTTPServer.server_bind(self)

class strictserver(ThreadingHTTPServer):
    allow_reuse_address = False
    daemon_threads = True
    request_queue_size = 256

    def handle_error(self, request, client_address):
        return

strictserver.server_bind = strictbind

class bridge:
    def __init__(self, mem=None, root=None, offs=None):
        self.mem = mem
        self.root = root
        self.offs = offs
        self.service = None
        self.server = None
        self.thread = None
        self.runstate = False
        self.ignored = []
        self.error = ""
        self.lastfill = None
        self._lastfill_lock = threading.Lock()

    @property
    def running(self):
        return self.runstate

    def startservice(self):
        if self.mem is None or self.root is None or self.offs is None:
            return False
        if self.service is None:
            self.service = chunkservice.service(self.mem, self.root, self.offs)
            self.service.vault = vault
        return True

    def holder(self):
        if self.root is None or not self.root.addr:
            return None
        coregui = self.root.findchild("CoreGui")
        if coregui is None or not coregui.addr:
            return None
        node = coregui.findchild("bihost")
        if node is None or not getattr(node, "addr", 0):
            return None
        return node

    def usable(self):
        if self.mem is None or not self.mem.valid():
            return False
        if self.root is None or not self.root.addr:
            return False
        return not self.stale()

    def holderaddr(self):
        node = self.holder()
        if node is None:
            return 0
        return getattr(node, "addr", 0) or 0

    def scriptbytecode(self, payload):
        if self.service is None:
            return ("", True)
        return self.service.scriptbytecode(payload)

    def scriptstate(self, payload):
        if self.service is None:
            return ("", True)
        return self.service.scriptstate(payload)

    def fireclickdetector(self, payload):
        if self.service is None:
            return ("the bridge is not ready", True)
        return self.service.fireclickdetector(payload)

    def fireproximityprompt(self, payload):
        if self.service is None:
            return ("the bridge is not ready", True)
        return self.service.fireproximityprompt(payload)

    def firetouchinterest(self, payload):
        if self.service is None:
            return ("the bridge is not ready", True)
        return self.service.firetouchinterest(payload)

    def fill(self, name, source, chunkname=None):
        if self.mem is None or not self.mem.valid():
            return (False, "roblox is not attached")
        holder = self.holder()
        if holder is None or not holder.addr:
            return (False, "the listener holder is missing")
        node = holder.findchild(name)
        if node is None or not node.addr:
            return (False, "the listener did not create " + name)
        raw = bytecode.compilewrapped(source, 2, 1)
        if not raw:
            return (False, bytecode.formaterror(chunkname or "", name))
        blob = bytecode.buildblob(raw)
        if not blob:
            return (False, "sign failed")
        ok, detail = chunkpool.installnode(self.mem, node, blob)
        if not ok:
            return (False, detail)
        with self._lastfill_lock:
            self.lastfill = {"name": name, "size": len(blob), "container": detail["container"]}
        return (True, detail)

    def startserver(self):
        global port
        self.closeforeign()
        self.closeserver()
        self.ignored = []
        first = baseport
        for candidate in range(first, first + portrange):
            server = self.bindsocket(candidate)
            if server is not None:
                self.server = server
                self.thread = threading.Thread(target=server.serve_forever, daemon=True)
                self.thread.start()
                self.runstate = True
                port = candidate
                listener["port"] = candidate
                listener["server"] = server
                self.error = ""
                return True
            if self.foreign(candidate):
                self.ignored.append(candidate)
        self.error = "no free port in %d..%d" % (first, first + portrange - 1)
        return False

    def probe(self, candidate, timeout=0.5):
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/health" % candidate, timeout=timeout) as answer:
                if answer.status != 200:
                    return None
                return json.loads(answer.read(4096).decode("utf-8", "replace"))
        except Exception:
            return None

    def foreign(self, candidate):
        report = self.probe(candidate)
        if not report:
            return False
        return report.get("process") != os.getpid() or report.get("port") != candidate

    def bindsocket(self, candidate):
        try:
            server = strictserver(("127.0.0.1", candidate), handler)
        except OSError:
            return None
        server.runner = self
        servers.append(server)
        return server

    def closeserver(self):
        closed = []
        for server in (self.server,):
            if server is None or any(server is item for item in closed):
                continue
            closed.append(server)
            self.shutdownsafe(server)
        for server in list(servers):
            if getattr(server, "runner", None) is not self:
                continue
            servers.remove(server)
            if any(server is item for item in closed):
                continue
            closed.append(server)
            self.shutdownsafe(server)
        if self.thread is not None and self.thread is not threading.current_thread():
            deadline = time.time() + 1.5
            while self.thread.is_alive() and time.time() < deadline:
                try:
                    self.thread.join(0.05)
                except KeyboardInterrupt:
                    continue
                except Exception:
                    break
        self.server = None
        self.thread = None
        for server in closed:
            if listener.get("server") is server:
                listener["server"] = None
        self.runstate = False

    def closeforeign(self):
        existing = listener.get("server")
        if existing is None or existing is self.server:
            return
        owner = getattr(existing, "runner", None)
        if owner is not None and owner is not self:
            owner.server = None
            owner.thread = None
            owner.runstate = False
        if existing in servers:
            servers.remove(existing)
        self.shutdownsafe(existing)
        listener["server"] = None

    def shutdownsafe(self, server, wait=1.5):
        guard = threading.Thread(target=server.shutdown, daemon=True)
        guard.start()
        deadline = time.time() + wait
        while guard.is_alive() and time.time() < deadline:
            try:
                guard.join(0.05)
            except KeyboardInterrupt:
                continue
            except Exception:
                break
        try:
            server.server_close()
        except Exception:
            pass
        for entry in list(servers):
            if entry is server:
                servers.remove(entry)

    def stale(self):
        if self.mem is None:
            return "roblox is not attached"
        if not self.mem.valid():
            return "roblox is not attached"
        base = getattr(self.mem, "base", 0) or 0
        if base and not self.mem.readbytes(base, 2):
            return "the memory handle is stale, roblox restarted"
        return ""

    def start(self):
        problem = self.stale()
        served = self.startservice()
        if problem:
            self.error = problem
            return (False, served)
        listened = self.startserver()
        if listened:
            listener["runner"] = self
            listener["server"] = self.server
            listener["port"] = port
            self.server.runner = self
        else:
            self.closeserver()
            if self.service:
                self.service.stop()
                self.service = None
        return (listened, served)

    def stop(self):
        owns = listener.get("server") is self.server and self.server is not None
        if owns:
            listener["active"] = False
        if listener.get("runner") is self:
            listener["runner"] = None
        wscloseall()
        clear_teleport_queue()
        rakqueue.clear()
        rakqueue.startedkey = None
        rakstophooks()
        queue.flush("the bridge stopped")
        self.closeserver()
        service = self.service
        self.service = None
        if service is not None:
            try:
                service.stop()
            except (Exception, KeyboardInterrupt):
                pass
        if self.mem is not None:
            chunkpool.cleanup(self.mem)
        self.runstate = False

    def report(self):
        bound = self.server.server_address[1] if self.server else port
        mem = self.mem
        detail = {
            "port": bound,
            "listening": self.running,
            "workspace": vault.root,
            "error": self.error,
            "attached": bool(mem is not None and mem.valid()),
            "pid": getattr(mem, "pid", 0) or 0,
        }
        detail["stale"] = bool(detail["attached"] and self.stale())
        if self.ignored:
            detail["ignored"] = list(self.ignored)
        if self.service:
            detail.update(self.service.report())
        return detail