import ctypes
import os
import signal
import struct
import threading
import time

from .mem import readmemory, writememory

libc = ctypes.CDLL(None, use_errno=True)
libc.ptrace.restype = ctypes.c_long
libc.ptrace.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]

ptracecont = 7
ptracegetregs = 12
ptracesetregs = 13
ptracegetfpregs = 14
ptracesetfpregs = 15
ptraceattach = 16
ptracedetach = 17
sysptrace = 101
systgkill = 234
syswaitpid = 61
wall = 0x40000000
fpregssize = 512
xmm0offset = 160
stacksize = 0x20000
sigstop = 19

lock = threading.Lock()
scratch = {}
scratchlock = threading.Lock()
gadgets = {}
gadgetslock = threading.Lock()
lastreturn = 0


class userregsstruct(ctypes.Structure):
    _fields_ = [
        ("r15", ctypes.c_ulonglong),
        ("r14", ctypes.c_ulonglong),
        ("r13", ctypes.c_ulonglong),
        ("r12", ctypes.c_ulonglong),
        ("rbp", ctypes.c_ulonglong),
        ("rbx", ctypes.c_ulonglong),
        ("r11", ctypes.c_ulonglong),
        ("r10", ctypes.c_ulonglong),
        ("r9", ctypes.c_ulonglong),
        ("r8", ctypes.c_ulonglong),
        ("rax", ctypes.c_ulonglong),
        ("rcx", ctypes.c_ulonglong),
        ("rdx", ctypes.c_ulonglong),
        ("rsi", ctypes.c_ulonglong),
        ("rdi", ctypes.c_ulonglong),
        ("orig_rax", ctypes.c_ulonglong),
        ("rip", ctypes.c_ulonglong),
        ("cs", ctypes.c_ulonglong),
        ("eflags", ctypes.c_ulonglong),
        ("rsp", ctypes.c_ulonglong),
        ("ss", ctypes.c_ulonglong),
        ("fs_base", ctypes.c_ulonglong),
        ("gs_base", ctypes.c_ulonglong),
        ("ds", ctypes.c_ulonglong),
        ("es", ctypes.c_ulonglong),
        ("fs", ctypes.c_ulonglong),
        ("gs", ctypes.c_ulonglong),
    ]


def ptrvalue(value):
    if value is None:
        return 0
    if isinstance(value, int):
        return value
    return int(getattr(value, "value", 0) or 0)


def signed64(value):
    value = int(value) & 0xFFFFFFFFFFFFFFFF
    return value - (1 << 64) if value & (1 << 63) else value


def ptrace(request, tid, addr=0, data=0):
    ctypes.set_errno(0)
    result = libc.ptrace(request, tid, ctypes.c_void_p(addr), ctypes.c_void_p(data))
    if result == -1:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))
    return result


def statusvalue(outer, tid=None):
    path = "/proc/%d/task/%d/status" % (outer, tid) if tid else "/proc/%d/status" % outer
    try:
        with open(path, "r") as handle:
            return handle.read()
    except OSError:
        return ""


def nspids(outer, tid=None):
    status = statusvalue(outer, tid)
    for line in status.splitlines():
        if line.startswith("NSpid:"):
            try:
                return [int(value) for value in line.split()[1:]]
            except ValueError:
                return []
    return []


def tracer(pid):
    status = statusvalue(pid)
    for line in status.splitlines():
        if line.startswith("TracerPid:"):
            try:
                return int(line.split()[1])
            except (IndexError, ValueError):
                return 0
    return 0


def threads(pid):
    try:
        names = os.listdir("/proc/%d/task" % pid)
    except OSError:
        return []
    entries = []
    for name in names:
        if not name.isdigit():
            continue
        tid = int(name)
        comm = ""
        state = "?"
        try:
            comm = open("/proc/%d/task/%d/comm" % (pid, tid), "r").read().strip()
        except OSError:
            pass
        try:
            raw = open("/proc/%d/task/%d/stat" % (pid, tid), "r").read()
            state = raw.rsplit(")", 1)[1].strip().split()[0]
        except (OSError, IndexError):
            pass
        entries.append((tid, state, comm))
    return entries


def threadstate(pid, tid):
    try:
        raw = open("/proc/%d/task/%d/stat" % (pid, tid), "r").read()
        return raw.rsplit(")", 1)[1].strip().split()[0]
    except (OSError, IndexError):
        return "?"


def threadorder(pid):
    entries = threads(pid)
    def score(entry):
        tid, state, comm = entry
        value = 0
        if state == "R":
            value += 100
        elif state not in ("S", "I", "D"):
            value += 40
        lower = comm.lower()
        for blocked in ("main", "render", "gpu", "audio", "crash", "jni", "present"):
            if blocked in lower:
                value += 20
                break
        if "worker" in lower or "task" in lower:
            value += 5
        return (value, tid)
    return [entry[0] for entry in sorted(entries, key=score)]


def stackmapping(pid, address):
    try:
        lines = open("/proc/%d/maps" % pid, "r").read().splitlines()
    except OSError:
        return None
    for line in lines:
        parts = line.split()
        if len(parts) < 2:
            continue
        bounds = parts[0].split("-")
        start = int(bounds[0], 16)
        end = int(bounds[1], 16)
        if start <= address < end and "rw" in parts[1]:
            return (start, end)
    return None


def findgadget(pid):
    with gadgetslock:
        cached = gadgets.get(pid)
        if cached:
            return cached
    try:
        lines = open("/proc/%d/maps" % pid, "r").read().splitlines()
    except OSError:
        return 0
    for line in lines:
        parts = line.split()
        if len(parts) < 2 or "r-xp" not in parts[1]:
            continue
        path = parts[-1] if len(parts) > 5 else ""
        if "libc" not in os.path.basename(path):
            continue
        a, b = [int(value, 16) for value in parts[0].split("-")]
        try:
            block = readmemory(pid, a, b - a)
        except Exception:
            continue
        index = block.find(b"\x0f\x05\xc3")
        if index >= 0:
            address = a + index
            with gadgetslock:
                gadgets[pid] = address
            return address
    return 0


def scratchstack(mem):
    pid = int(getattr(mem, "pid", 0) or 0)
    if not pid:
        return 0
    with scratchlock:
        cached = scratch.get(pid)
        if cached:
            probe = mem.readbytes(cached, 8)
            if len(probe) == 8:
                return cached
            scratch.pop(pid, None)
        allocator = getattr(mem, "alloc", None)
        if allocator is None:
            return 0
        address = allocator(stacksize)
        if not address:
            return 0
        scratch[pid] = address
        return address


class proxysession:
    def __init__(self, parent, target, depth, target_inner, gadget):
        self.parent = parent
        self.target = target
        self.depth = depth
        self.target_inner = target_inner
        self.gadget = gadget
        self.saved = userregsstruct()
        self.buf = 0
        self.stk = 0
        self.regs_buf = 0
        self.fp_buf = 0
        self.status_buf = 0
        self.attached = False
        self.map_end = 0

    def open(self):
        ptrace(ptraceattach, self.parent)
        try:
            waited, status = os.waitpid(self.parent, wall)
        except OSError:
            raise
        if waited != self.parent or not os.WIFSTOPPED(status):
            raise OSError(0, "could not stop the launcher process")
        self.attached = True
        ptrace(ptracegetregs, self.parent, 0, ctypes.addressof(self.saved))
        mapping = stackmapping(self.parent, self.saved.rsp)
        if mapping is None:
            raise OSError(0, "the launcher stack is unavailable")
        start, end = mapping
        base = (self.saved.rsp - 0x8000) & ~0xF
        if base < start + 0x1000:
            base = (start + 0x1000 + 0xF) & ~0xF
        if base + 0x1200 > end:
            raise OSError(0, "there is not enough launcher stack for the native call")
        self.buf = base
        self.status_buf = base
        self.regs_buf = base + 0x100
        self.fp_buf = base + 0x300
        self.stk = base + 0x1000
        self.map_end = end
        if not writememory(self.parent, base, b"\x00" * 0x1200):
            raise OSError(0, "could not prepare the launcher scratch area")
        return self

    def sc(self, number, args=(), timeout=3.0):
        regs = userregsstruct()
        ctypes.memmove(ctypes.addressof(regs), ctypes.addressof(self.saved), ctypes.sizeof(self.saved))
        regs.rip = self.gadget
        regs.rsp = self.stk
        regs.orig_rax = 0xFFFFFFFFFFFFFFFF
        regs.rax = int(number) & 0xFFFFFFFFFFFFFFFF
        values = [regs.rdi, regs.rsi, regs.rdx, regs.r10, regs.r8, regs.r9]
        for index, value in enumerate(args):
            values[index] = int(value) & 0xFFFFFFFFFFFFFFFF
        regs.rdi, regs.rsi, regs.rdx, regs.r10, regs.r8, regs.r9 = values
        if not writememory(self.parent, self.stk, b"\x00" * 8):
            raise OSError(0, "could not write the syscall return slot")
        ptrace(ptracesetregs, self.parent, 0, ctypes.addressof(regs))
        ptrace(ptracecont, self.parent, 0, 0)
        deadline = time.monotonic() + timeout
        continues = 0
        while True:
            try:
                waited, status = os.waitpid(self.parent, os.WNOHANG | wall)
            except ChildProcessError:
                self.attached = False
                raise OSError(0, "the launcher process ended")
            if waited == self.parent:
                if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                    self.attached = False
                    raise OSError(0, "the launcher process ended")
                if os.WIFSTOPPED(status):
                    stop = os.WSTOPSIG(status)
                    current = userregsstruct()
                    ptrace(ptracegetregs, self.parent, 0, ctypes.addressof(current))
                    if current.rip == 0:
                        return signed64(current.rax)
                    continues += 1
                    if continues > 64:
                        raise OSError(0, "too many launcher signal stops")
                    ptrace(ptracecont, self.parent, 0, 0)
                    continue
            if time.monotonic() >= deadline:
                raise TimeoutError("native syscall timed out")
            time.sleep(0.001)

    def close(self, force=False):
        if not self.attached:
            return
        try:
            if force:
                try:
                    os.kill(self.parent, signal.SIGSTOP)
                except Exception:
                    pass
                try:
                    os.waitpid(self.parent, wall)
                except Exception:
                    pass
            ptrace(ptracesetregs, self.parent, 0, ctypes.addressof(self.saved))
            ptrace(ptracedetach, self.parent, 0, 0)
        except OSError:
            pass
        self.attached = False


def directinvoke(mem, target, args, xmm0=None, timeout=10000):
    pid = int(getattr(mem, "pid", 0) or 0)
    scratch = scratchstack(mem)
    if not scratch:
        return (False, "could not allocate the native call data")
    top = (scratch + stacksize) & ~0xF
    return_address = top - 8
    if not mem.writebytes(return_address, b"\x00" * 8):
        return (False, "could not prepare the native call stack")
    errors = []
    with lock:
        for tid in threadorder(pid):
            try:
                ptrace(ptraceattach, tid)
            except OSError:
                errors.append("could not attach to thread %d" % tid)
                continue
            attached = True
            saved = userregsstruct()
            fp_saved = ctypes.create_string_buffer(fpregssize)
            getfp = False
            try:
                deadline = time.monotonic() + 0.5
                while True:
                    try:
                        waited, status = os.waitpid(tid, os.WNOHANG | wall)
                    except ChildProcessError:
                        raise OSError(0, "the thread ended before it could be attached")
                    if waited == tid:
                        break
                    if time.monotonic() >= deadline:
                        raise OSError(0, "could not stop thread %d" % tid)
                    time.sleep(0.001)
                ptrace(ptracegetregs, tid, 0, ctypes.addressof(saved))
                try:
                    ptrace(ptracegetfpregs, tid, 0, ctypes.addressof(fp_saved))
                    getfp = True
                except OSError:
                    getfp = False
                regs = userregsstruct()
                ctypes.memmove(ctypes.addressof(regs), ctypes.addressof(saved), ctypes.sizeof(saved))
                regs.rip = int(target) & 0xFFFFFFFFFFFFFFFF
                regs.rsp = return_address
                regs.orig_rax = 0xFFFFFFFFFFFFFFFF
                regs.rax = 0
                names = ("rdi", "rsi", "rdx", "rcx", "r8", "r9")
                for index, name in enumerate(names):
                    if index < len(args):
                        setattr(regs, name, int(args[index]) & 0xFFFFFFFFFFFFFFFF)
                ptrace(ptracesetregs, tid, 0, ctypes.addressof(regs))
                if xmm0 is not None:
                    if not getfp:
                        raise OSError(0, "the floating point state is unavailable")
                    work = ctypes.create_string_buffer(fp_saved.raw, fpregssize)
                    value = struct.pack("<f", ctypes.c_float(xmm0).value)
                    work[xmm0offset:xmm0offset + 16] = value + b"\x00" * 12
                    ptrace(ptracesetfpregs, tid, 0, ctypes.addressof(work))
                ptrace(ptracecont, tid, 0, 0)
                deadline = time.monotonic() + max(0.001, float(timeout) / 1000.0)
                timed_out = False
                while True:
                    try:
                        waited, status = os.waitpid(tid, os.WNOHANG | wall)
                    except ChildProcessError:
                        raise OSError(0, "the thread ended during the native call")
                    if waited == tid:
                        break
                    if time.monotonic() >= deadline:
                        timed_out = True
                        break
                    time.sleep(0.001)
                if timed_out:
                    return (False, "the native call did not finish")
                sig = os.WSTOPSIG(status) if os.WIFSTOPPED(status) else 0
                now = userregsstruct()
                ptrace(ptracegetregs, tid, 0, ctypes.addressof(now))
                ok = sig == signal.SIGSEGV and now.rip == 0
                detail = "1" if ok else "the native call stopped with signal %d at %#x" % (sig, now.rip)
                ptrace(ptracesetregs, tid, 0, ctypes.addressof(saved))
                if getfp:
                    ptrace(ptracesetfpregs, tid, 0, ctypes.addressof(fp_saved))
                ptrace(ptracedetach, tid, 0, 0)
                attached = False
                if ok:
                    return (True, detail)
                errors.append(detail)
            except OSError as problem:
                errors.append(str(problem))
                try:
                    if attached:
                        ptrace(ptracesetregs, tid, 0, ctypes.addressof(saved))
                        if getfp:
                            ptrace(ptracesetfpregs, tid, 0, ctypes.addressof(fp_saved))
                        ptrace(ptracedetach, tid, 0, 0)
                except OSError:
                    pass
                continue
        return (False, errors[0] if errors else "no attachable thread is available")


def proxyinvoke(mem, target, args, xmm0=None, timeout=10000):
    target_pid = int(getattr(mem, "pid", 0) or 0)
    parent = tracer(target_pid)
    if not parent:
        return directinvoke(mem, target, args, xmm0=xmm0, timeout=timeout)
    status = statusvalue(parent)
    threadcount = 0
    for line in status.splitlines():
        if line.startswith("Threads:"):
            try:
                threadcount = int(line.split()[1])
            except (IndexError, ValueError):
                threadcount = 0
    if threadcount != 1:
        return (False, "the launcher process is multi-threaded")
    parent_ns = nspids(parent)
    target_ns = nspids(target_pid)
    if not parent_ns or not target_ns:
        return (False, "the process namespace is unavailable")
    depth = len(parent_ns)
    target_inner = target_ns[depth - 1] if len(target_ns) >= depth else target_pid
    gadget = findgadget(parent)
    if not gadget:
        return (False, "the launcher syscall gadget is unavailable")
    candidates = []
    def collect():
        for tid in threadorder(target_pid):
            if threadstate(target_pid, tid) == "R":
                continue
            ns = nspids(target_pid, tid)
            inner = ns[depth - 1] if len(ns) >= depth else tid
            candidates.append((tid, inner))
    collect()
    for attempt in range(30):
        if candidates:
            break
        time.sleep(0.01)
        collect()
    if not candidates:
        return (False, "no idle thread is available for the native call")
    session = None
    errors = []
    with lock:
        session = proxysession(parent, target_pid, depth, target_inner, gadget)
        try:
            session.open()
        except (OSError, TimeoutError) as problem:
            return (False, str(problem))
        try:
            for outer_tid, inner_tid in candidates:
                try:
                    if session.sc(systgkill, (target_inner, inner_tid, sigstop), timeout=1.0) != 0:
                        errors.append("could not stop thread %d" % outer_tid)
                        continue
                    stopped = session.sc(syswaitpid, (inner_tid, session.status_buf, wall), timeout=1.0)
                    if stopped != inner_tid:
                        errors.append("could not wait for thread %d" % outer_tid)
                        continue
                    raw_status = readmemory(parent, session.status_buf, 4)
                    status_value = int.from_bytes(raw_status, "little") if len(raw_status) == 4 else 0
                    if not os.WIFSTOPPED(status_value):
                        errors.append("thread %d did not enter a ptrace stop" % outer_tid)
                        continue
                    saved_target = userregsstruct()
                    if session.sc(sysptrace, (ptracegetregs, inner_tid, 0, session.regs_buf), timeout=1.0) != 0:
                        errors.append("could not read the target thread registers")
                        try:
                            session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                        except Exception:
                            pass
                        continue
                    raw_regs = readmemory(parent, session.regs_buf, ctypes.sizeof(userregsstruct))
                    if len(raw_regs) != ctypes.sizeof(userregsstruct):
                        errors.append("could not read the target thread registers")
                        try:
                            session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                        except Exception:
                            pass
                        continue
                    ctypes.memmove(ctypes.addressof(saved_target), raw_regs, ctypes.sizeof(saved_target))
                    original_fp = None
                    if xmm0 is not None:
                        if session.sc(sysptrace, (ptracegetfpregs, inner_tid, 0, session.fp_buf), timeout=1.0) != 0:
                            errors.append("could not read the target thread float state")
                            try:
                                session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                            except Exception:
                                pass
                            continue
                        original_fp = readmemory(parent, session.fp_buf, fpregssize)
                        if len(original_fp) != fpregssize:
                            errors.append("could not read the target thread float state")
                            try:
                                session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                            except Exception:
                                pass
                            continue
                        work_fp = bytearray(original_fp)
                        work_fp[xmm0offset:xmm0offset + 16] = struct.pack("<f", ctypes.c_float(xmm0).value) + b"\x00" * 12
                        if not writememory(parent, session.fp_buf, bytes(work_fp)):
                            errors.append("could not write the target thread float state")
                            try:
                                session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                            except Exception:
                                pass
                            continue
                        if session.sc(sysptrace, (ptracesetfpregs, inner_tid, 0, session.fp_buf), timeout=1.0) != 0:
                            errors.append("could not write the target thread float state")
                            try:
                                session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                            except Exception:
                                pass
                            continue
                    scratch = scratchstack(mem)
                    if scratch:
                        return_address = ((scratch + stacksize) & ~0xF) - 8
                    else:
                        mapping = stackmapping(target_pid, saved_target.rsp)
                        scratch = (saved_target.rsp - 0x8000) & ~0xF
                        if mapping is not None:
                            start, end = mapping
                            if scratch < start + 0x1000:
                                scratch = (start + 0x1000 + 0xF) & ~0xF
                            if scratch - 0x4000 < start + 0x1000:
                                scratch = (start + 0x5000 + 0xF) & ~0xF
                        return_address = scratch - 8 if scratch else 0
                    if not return_address or not writememory(target_pid, return_address, b"\x00" * 8):
                        errors.append("could not prepare the target call stack")
                        try:
                            if original_fp is not None:
                                writememory(parent, session.fp_buf, original_fp)
                                session.sc(sysptrace, (ptracesetfpregs, inner_tid, 0, session.fp_buf), timeout=1.0)
                            session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                        except Exception:
                            pass
                        continue
                    modified = userregsstruct()
                    ctypes.memmove(ctypes.addressof(modified), ctypes.addressof(saved_target), ctypes.sizeof(saved_target))
                    modified.rip = int(target) & 0xFFFFFFFFFFFFFFFF
                    modified.rsp = return_address
                    modified.orig_rax = 0xFFFFFFFFFFFFFFFF
                    modified.rax = 0
                    names = ("rdi", "rsi", "rdx", "rcx", "r8", "r9")
                    for index, name in enumerate(names):
                        if index < len(args):
                            setattr(modified, name, int(args[index]) & 0xFFFFFFFFFFFFFFFF)
                    raw_modified = ctypes.string_at(ctypes.addressof(modified), ctypes.sizeof(modified))
                    if not writememory(parent, session.regs_buf, raw_modified):
                        errors.append("could not write the target thread registers")
                        try:
                            if original_fp is not None:
                                writememory(parent, session.fp_buf, original_fp)
                                session.sc(sysptrace, (ptracesetfpregs, inner_tid, 0, session.fp_buf), timeout=1.0)
                            session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                        except Exception:
                            pass
                        continue
                    if session.sc(sysptrace, (ptracesetregs, inner_tid, 0, session.regs_buf), timeout=1.0) != 0:
                        errors.append("could not write the target thread registers")
                        try:
                            if original_fp is not None:
                                writememory(parent, session.fp_buf, original_fp)
                                session.sc(sysptrace, (ptracesetfpregs, inner_tid, 0, session.fp_buf), timeout=1.0)
                            session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                        except Exception:
                            pass
                        continue
                    if session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0) != 0:
                        errors.append("could not start the target thread")
                        continue
                    completed = False
                    detail = "the native call did not finish"
                    wait_seconds = max(0.05, float(timeout) / 1000.0)
                    deadline = time.monotonic() + wait_seconds
                    while time.monotonic() < deadline:
                        remaining = max(0.05, min(1.0, deadline - time.monotonic()))
                        try:
                            result = session.sc(syswaitpid, (inner_tid, session.status_buf, wall), timeout=remaining)
                        except TimeoutError:
                            break
                        if result != inner_tid:
                            detail = "the target thread wait failed (%d)" % result
                            break
                        raw_status = readmemory(parent, session.status_buf, 4)
                        status_value = int.from_bytes(raw_status, "little") if len(raw_status) == 4 else 0
                        if not os.WIFSTOPPED(status_value):
                            detail = "the target thread ended during the native call"
                            break
                        stop_signal = os.WSTOPSIG(status_value)
                        if session.sc(sysptrace, (ptracegetregs, inner_tid, 0, session.regs_buf), timeout=1.0) != 0:
                            detail = "could not read the native call result"
                            break
                        raw_after = readmemory(parent, session.regs_buf, ctypes.sizeof(userregsstruct))
                        if len(raw_after) != ctypes.sizeof(userregsstruct):
                            detail = "could not read the native call result"
                            break
                        after = userregsstruct()
                        ctypes.memmove(ctypes.addressof(after), raw_after, ctypes.sizeof(after))
                        if stop_signal == signal.SIGSEGV and after.rip == 0:
                            completed = True
                            detail = "1"
                            global lastreturn
                            lastreturn = signed64(after.rax)
                            break
                        if stop_signal in (signal.SIGSTOP, signal.SIGCHLD, signal.SIGTRAP):
                            session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                            continue
                        detail = "the native call stopped with signal %d at %#x" % (stop_signal, after.rip)
                        break
                    raw_original = ctypes.string_at(ctypes.addressof(saved_target), ctypes.sizeof(saved_target))
                    writememory(parent, session.regs_buf, raw_original)
                    session.sc(sysptrace, (ptracesetregs, inner_tid, 0, session.regs_buf), timeout=1.0)
                    if original_fp is not None:
                        writememory(parent, session.fp_buf, original_fp)
                        session.sc(sysptrace, (ptracesetfpregs, inner_tid, 0, session.fp_buf), timeout=1.0)
                    session.sc(sysptrace, (ptracecont, inner_tid, 0, 0), timeout=1.0)
                    if completed:
                        return (True, detail)
                    errors.append(detail)
                    break
                except (OSError, TimeoutError) as problem:
                    errors.append(str(problem))
                    break
        finally:
            session.close()
    return (False, errors[0] if errors else "no attachable thread is available")


def invoke(mem, target, args, xmm0=None, timeout=10000):
    if mem is None or not mem.valid():
        return (False, "roblox is not attached")
    if not target:
        return (False, "native call target is unavailable")
    pid = int(getattr(mem, "pid", 0) or 0)
    if not pid:
        return (False, "the Roblox process is unavailable")
    if tracer(pid):
        return proxyinvoke(mem, target, args, xmm0=xmm0, timeout=timeout)
    return directinvoke(mem, target, args, xmm0=xmm0, timeout=timeout)


def callclick(mem, target, detector, distance, player, hover=False, parent=0, hover_enter=False, timeout=10000):
    if mem is None or not mem.valid():
        return (False, "roblox is not attached")
    if not target or not player:
        return (False, "native call arguments are unavailable")
    if hover_enter:
        if not detector or not parent:
            return (False, "native call arguments are unavailable")
        return invoke(mem, target, [parent, 1, player], xmm0=distance, timeout=timeout)
    if not detector:
        return (False, "native call arguments are unavailable")
    if hover:
        return invoke(mem, target, [detector, player], timeout=timeout)
    return invoke(mem, target, [detector, player], xmm0=distance, timeout=timeout)


def callproximityprompt(mem, target, prompt, timeout=10000):
    if mem is None or not mem.valid():
        return (False, "roblox is not attached")
    if not target or not prompt:
        return (False, "native call arguments are unavailable")
    return invoke(mem, target, [prompt], timeout=timeout)


def calltouch(mem, target, handler, first, second, state, timeout=10000):
    if mem is None or not mem.valid():
        return (False, "roblox is not attached")
    if not target or not handler or not first or not second:
        return (False, "native call arguments are unavailable")
    return invoke(mem, target, [handler, first, second, int(state), 1], timeout=timeout)
