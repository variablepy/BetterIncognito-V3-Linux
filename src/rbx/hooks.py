import base64
import ctypes
import json
import os
import signal
import struct
import threading
import time
from collections import deque

from .mem import mapsfor, readmemory, writememory
from . import nativecall

pagesize = 0x1000
pagealign = pagesize - 1
slot_size = 0x1000
slot_magic = 0x00
slot_state = 0x08
slot_pending = 0x10
slot_sequence = 0x18
slot_flags = 0x20
slot_target = 0x28
slot_trampoline = 0x30
slot_packetid = 0x38
slot_length = 0x40
slot_decision = 0x48
slot_blocked = 0x50
slot_retval = 0x58
slot_replytoken = 0x60
slot_regs_override = 0x68
slot_reserved_a = 0x70
slot_reserved_b = 0x78
slot_snapshot = 0x80
slot_override = 0x100
slot_payload = 0x180
slot_payload_size = 3584
slot_magic_value = int.from_bytes(b"BIHKSLOT", "little")
vtpage_magic = int.from_bytes(b"BIHVTPAG", "little")
state_idle = 0
state_claimed = 1
state_waiting = 2
decision_pass = 0
decision_block = 1
spin_default = 200000
mask64 = 0xFFFFFFFFFFFFFFFF

slot_reg_offsets = {
    "rax": slot_snapshot + 0x00,
    "rbx": slot_snapshot + 0x08,
    "rcx": slot_snapshot + 0x10,
    "rdx": slot_snapshot + 0x18,
    "rsi": slot_snapshot + 0x20,
    "rdi": slot_snapshot + 0x28,
    "rbp": slot_snapshot + 0x30,
    "rsp": slot_snapshot + 0x38,
    "r8": slot_snapshot + 0x40,
    "r9": slot_snapshot + 0x48,
    "r10": slot_snapshot + 0x50,
    "r11": slot_snapshot + 0x58,
    "r12": slot_snapshot + 0x60,
    "r13": slot_snapshot + 0x68,
    "r14": slot_snapshot + 0x70,
    "r15": slot_snapshot + 0x78,
}
slot_override_offsets = {
    name: slot_override + (slot_reg_offsets[name] - slot_snapshot)
    for name in slot_reg_offsets
}
slot_reg_names = tuple(slot_reg_offsets.keys())

regnum = {
    "rax": 0, "rcx": 1, "rdx": 2, "rbx": 3, "rsp": 4,
    "rbp": 5, "rsi": 6, "rdi": 7, "r8": 8, "r9": 9,
    "r10": 10, "r11": 11, "r12": 12, "r13": 13, "r14": 14, "r15": 15,
}
stack_slots = {
    "rax": 0x70, "rcx": 0x68, "rdx": 0x60, "rbx": 0x58,
    "rbp": 0x50, "rsi": 0x48, "rdi": 0x40, "r8": 0x38,
    "r9": 0x30, "r10": 0x28, "r11": 0x20, "r12": 0x18,
    "r13": 0x10, "r14": 0x08, "r15": 0x00,
}
frame_flags = 0x78
frame_size = 0x80

elflock = threading.Lock()
elfcache = {}
libccachelock = threading.Lock()
libccache = {}
invokelock = threading.Lock()


def readlocalfile(path):
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError:
        return b""


def parsedynsym(raw):
    if len(raw) < 0x40 or raw[:4] != b"\x7fELF" or raw[4] != 2:
        return {}
    e_shoff = struct.unpack_from("<Q", raw, 0x28)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", raw, 0x3A)
    sections = []
    if e_shoff and e_shentsize >= 64 and e_shnum:
        for index in range(e_shnum):
            offset = e_shoff + index * e_shentsize
            if offset + 64 > len(raw):
                break
            values = struct.unpack_from("<IIQQQQIIQQ", raw, offset)
            sections.append((values[1], values[4], values[5], values[6], values[9] or 24))
    symbols = {}
    for section in sections:
        kind, offset, size, link, entsize = section
        if kind != 11:
            continue
        if link >= len(sections):
            continue
        strkind, stroff, strsize, _, _ = sections[link]
        strtab = raw[stroff:stroff + strsize]
        count = size // entsize
        for index in range(count):
            entry = offset + index * entsize
            if entry + 24 > len(raw):
                break
            nameoff, info, other, shndx, value, ssize = struct.unpack_from("<IBBHQQ", raw, entry)
            if not nameoff or not value:
                continue
            end = strtab.find(b"\x00", nameoff)
            if end < 0:
                continue
            name = strtab[nameoff:end].decode("utf-8", "replace")
            if name not in symbols:
                symbols[name] = value
        break
    return symbols


def elfpath(pid, path):
    if not path:
        return ""
    candidate = "/proc/%d/root%s" % (pid, path) if path.startswith("/") else path
    if os.path.isfile(candidate):
        return candidate
    if os.path.isfile(path):
        return path
    return ""


def elfsymbols(pid, path):
    key = (pid, path)
    with elflock:
        cached = elfcache.get(key)
        if cached is not None:
            return cached
    raw = readlocalfile(elfpath(pid, path))
    symbols = parsedynsym(raw)
    if len(elfcache) > 32:
        elfcache.clear()
    with elflock:
        elfcache[key] = symbols
    return symbols


def libcmap(pid):
    with libccachelock:
        cached = libccache.get(pid)
        if cached is not None:
            return cached
    bases = {}
    for start, end, perm, offset, path in mapsfor(pid):
        name = os.path.basename(path)
        if not name.startswith("libc.so"):
            continue
        load = start - offset
        if path not in bases or load < bases[path]:
            bases[path] = load
    if not bases:
        result = (0, "")
    else:
        path = min(bases, key=lambda key: bases[key])
        result = (bases[path], path)
    with libccachelock:
        libccache[pid] = result
    return result


def libcaddr(target, name):
    pid = int(getattr(target, "pid", target) or 0)
    if not pid:
        return 0
    base, path = libcmap(pid)
    if not base or not path:
        return 0
    offset = elfsymbols(pid, path).get(name, 0)
    if not offset:
        return 0
    return base + offset


def directcallvalue(mem, target, args=(), xmm0=None, timeout=10000):
    pid = int(getattr(mem, "pid", 0) or 0)
    scratch = nativecall.scratchstack(mem)
    if not scratch:
        return (False, "could not allocate the native call data")
    top = (scratch + nativecall.stacksize) & ~0xF
    return_address = top - 8
    if not mem.writebytes(return_address, b"\x00" * 8):
        return (False, "could not prepare the native call stack")
    errors = []
    with nativecall.lock:
        for tid in nativecall.threadorder(pid):
            attached = False
            saved = nativecall.userregsstruct()
            fp_saved = ctypes.create_string_buffer(nativecall.fpregssize)
            getfp = False
            try:
                nativecall.ptrace(nativecall.ptraceattach, tid)
                attached = True
                deadline = time.monotonic() + 0.5
                while True:
                    try:
                        waited, status = os.waitpid(tid, os.WNOHANG | nativecall.wall)
                    except ChildProcessError:
                        raise OSError(0, "the thread ended before it could be attached")
                    if waited == tid:
                        break
                    if time.monotonic() >= deadline:
                        raise OSError(0, "could not stop thread %d" % tid)
                    time.sleep(0.001)
                nativecall.ptrace(nativecall.ptracegetregs, tid, 0, ctypes.addressof(saved))
                try:
                    nativecall.ptrace(nativecall.ptracegetfpregs, tid, 0, ctypes.addressof(fp_saved))
                    getfp = True
                except OSError:
                    getfp = False
                regs = nativecall.userregsstruct()
                ctypes.memmove(ctypes.addressof(regs), ctypes.addressof(saved), ctypes.sizeof(saved))
                regs.rip = int(target) & mask64
                regs.rsp = return_address
                regs.orig_rax = mask64
                regs.rax = 0
                names = ("rdi", "rsi", "rdx", "rcx", "r8", "r9")
                for index, name in enumerate(names):
                    if index < len(args):
                        setattr(regs, name, int(args[index]) & mask64)
                nativecall.ptrace(nativecall.ptracesetregs, tid, 0, ctypes.addressof(regs))
                if xmm0 is not None:
                    if not getfp:
                        raise OSError(0, "the floating point state is unavailable")
                    work = ctypes.create_string_buffer(fp_saved.raw, nativecall.fpregssize)
                    value = struct.pack("<f", ctypes.c_float(xmm0).value)
                    work[nativecall.xmm0offset:nativecall.xmm0offset + 16] = value + b"\x00" * 12
                    nativecall.ptrace(nativecall.ptracesetfpregs, tid, 0, ctypes.addressof(work))
                nativecall.ptrace(nativecall.ptracecont, tid, 0, 0)
                deadline = time.monotonic() + max(0.001, float(timeout) / 1000.0)
                stopped = False
                while True:
                    try:
                        waited, status = os.waitpid(tid, os.WNOHANG | nativecall.wall)
                    except ChildProcessError:
                        raise OSError(0, "the thread ended during the native call")
                    if waited == tid:
                        stopped = True
                        break
                    if time.monotonic() >= deadline:
                        break
                    time.sleep(0.001)
                ok = False
                detail = "the native call did not finish"
                value = 0
                if stopped:
                    now = nativecall.userregsstruct()
                    nativecall.ptrace(nativecall.ptracegetregs, tid, 0, ctypes.addressof(now))
                    sig = os.WSTOPSIG(status) if os.WIFSTOPPED(status) else 0
                    ok = sig == signal.SIGSEGV and now.rip == 0
                    detail = "1" if ok else "the native call stopped with signal %d at %#x" % (sig, now.rip)
                    value = int(now.rax) & mask64
                else:
                    try:
                        os.kill(tid, signal.SIGSTOP)
                        os.waitpid(tid, nativecall.wall)
                    except OSError:
                        pass
                try:
                    nativecall.ptrace(nativecall.ptracesetregs, tid, 0, ctypes.addressof(saved))
                    if getfp:
                        nativecall.ptrace(nativecall.ptracesetfpregs, tid, 0, ctypes.addressof(fp_saved))
                    nativecall.ptrace(nativecall.ptracedetach, tid, 0, 0)
                except OSError:
                    pass
                attached = False
                if ok:
                    return (True, value)
                errors.append(detail)
            except OSError as problem:
                errors.append(str(problem))
                try:
                    if attached:
                        nativecall.ptrace(nativecall.ptracesetregs, tid, 0, ctypes.addressof(saved))
                        if getfp:
                            nativecall.ptrace(nativecall.ptracesetfpregs, tid, 0, ctypes.addressof(fp_saved))
                        nativecall.ptrace(nativecall.ptracedetach, tid, 0, 0)
                except OSError:
                    pass
                continue
    return (False, errors[0] if errors else "no attachable thread is available")


def callnative(mem, target, args=(), xmm0=None, timeout=10000):
    pid = int(getattr(mem, "pid", 0) or 0)
    if not pid or not target:
        return (False, "native call target is unavailable")
    if nativecall.tracer(pid):
        with invokelock:
            ok, detail = nativecall.proxyinvoke(mem, target, args, xmm0=xmm0, timeout=timeout)
            if ok:
                return (True, int(nativecall.lastreturn) & mask64)
            return (False, detail)
    return directcallvalue(mem, target, args, xmm0=xmm0, timeout=timeout)


class remoteblock(int):
    def __new__(cls, address, size, mem, owned=True):
        obj = int.__new__(cls, int(address))
        obj.address = int(address)
        obj.size = int(size)
        obj.mem = mem
        obj.owned = bool(owned)
        return obj

    def write(self, data, offset=0):
        payload = bytes(data)
        if not payload:
            return True
        return bool(self.mem.writebytes(int(self) + int(offset), payload))

    def read(self, offset=0, size=None):
        if size is None:
            size = self.size - int(offset)
        return self.mem.readbytes(int(self) + int(offset), int(size))

    def free(self):
        if not self.owned:
            return True
        return unmapremote(self.mem, int(self), self.size)


def mmapremote(mem, size, prot=7):
    pid = int(getattr(mem, "pid", 0) or 0)
    target = libcaddr(mem, "mmap")
    if not pid or not target:
        return 0
    aligned = max(pagesize, (int(size) + pagealign) & ~pagealign)
    ok, value = callnative(mem, target, [0, aligned, int(prot), 0x22, -1, 0], timeout=20000)
    if not ok:
        return 0
    address = int(value) & mask64
    if address < 0x10000 or address >= 0x8000000000000000:
        return 0
    for start, end, perm, offset, path in mapsfor(pid):
        if start <= address < end:
            return address
    return 0


def unmapremote(mem, address, size):
    target = libcaddr(mem, "munmap")
    if not target or not address:
        return False
    aligned = max(pagesize, (int(size) + pagealign) & ~pagealign)
    ok, value = callnative(mem, target, [int(address), aligned], timeout=20000)
    return bool(ok and (int(value) & mask64) == 0)


def makeexec(mem, address, size, prot=7):
    if not address or size <= 0:
        return False
    start = int(address) & ~pagealign
    end = (int(address) + int(size) + pagealign) & ~pagealign
    length = end - start
    target = libcaddr(mem, "mprotect")
    if target:
        ok, value = callnative(mem, target, [start, length, int(prot)], timeout=20000)
        if ok and (int(value) & mask64) == 0:
            return True
    wrapper = libcaddr(mem, "syscall")
    if wrapper:
        ok, value = callnative(mem, wrapper, [10, start, length, int(prot)], timeout=20000)
        if ok and (int(value) & mask64) == 0:
            return True
    return False


def alloccode(mem, size=pagesize, prot=7):
    aligned = max(pagesize, (int(size) + pagealign) & ~pagealign)
    address = mmapremote(mem, aligned, 7)
    if address:
        return remoteblock(address, aligned, mem, True)
    allocator = getattr(mem, "alloc", None)
    fallback = getattr(mem, "fallback", None)
    if allocator is not None and fallback is not None:
        address = allocator(int(size))
        if address and makeexec(mem, address, int(size), 7):
            return remoteblock(address, int(size), mem, False)
    return None


def allocdata(mem, size=pagesize):
    aligned = max(pagesize, (int(size) + pagealign) & ~pagealign)
    address = mmapremote(mem, aligned, 3)
    if address:
        return remoteblock(address, aligned, mem, True)
    allocator = getattr(mem, "alloc", None)
    fallback = getattr(mem, "fallback", None)
    if allocator is not None and fallback is not None:
        address = allocator(int(size))
        if address:
            return remoteblock(address, int(size), mem, False)
    return None


def allocbuffer(mem, data=b"", size=0):
    payload = bytes(data)
    total = max(1, len(payload), int(size))
    block = allocdata(mem, total)
    if block is None:
        return None
    if payload and not block.write(payload):
        block.free()
        return None
    return block


def injectsend(mem, target, payload=b"", args=(), argindex=None, timeout=10000, release=True):
    block = allocbuffer(mem, payload)
    if block is None:
        return (False, "could not allocate the native packet buffer")
    values = list(args)
    if argindex is None:
        values.append(int(block))
    else:
        while len(values) <= int(argindex):
            values.append(0)
        values[int(argindex)] = int(block)
    ok, value = callnative(mem, target, values, timeout=timeout)
    if release:
        block.free()
    return (ok, value)


def injectreceive(data=b"", mem=None, target=None, args=(), argindex=None,
                  timeout=10000, release=True):
    bridgestyle = mem is None and target is None
    if not bridgestyle:
        if mem is None or not mem.valid() or not target:
            return (False, "native call target is unavailable")
        if isinstance(data, str):
            data = data.encode("utf-8", "replace")
        try:
            payload = bytes(data)
        except Exception:
            payload = b""
        ok, value = injectsend(mem, int(target), payload, args=args or (),
                               argindex=argindex, timeout=timeout, release=release)
        return (ok, value)
    mem = packetconfig.get("mem") or service.mem
    if mem is None or not mem.valid():
        return False
    if isinstance(data, str):
        data = data.encode("utf-8", "replace")
    try:
        payload = bytes(data)
    except Exception:
        payload = b""
    if not payload:
        return False
    base = int(getattr(mem, "base", 0) or 0)
    if not base:
        return False
    objects = resolvenet(mem)
    replicator = int(objects.get("replicator", 0) or 0)
    if not replicator:
        return False
    dispatch = base + rvafor(None, "RecvDispatch", 0x6401BF2)
    if not dispatch:
        return False
    payloadblock = allocbuffer(mem, payload)
    if payloadblock is None:
        return False
    msgblock = allocdata(mem, 0x100)
    if msgblock is None:
        return False
    msg = bytearray(0x100)
    struct.pack_into("<Q", msg, 0x00, mask64)
    struct.pack_into("<Q", msg, 0x10, int(payloadblock))
    struct.pack_into("<Q", msg, 0x18, len(payload))
    msg[0x88] = 0
    if not msgblock.write(bytes(msg)):
        return False
    ok, value = callnative(mem, dispatch, [replicator, int(msgblock)], timeout=timeout)
    return bool(ok)


legacyprefixes = {0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65, 0x66, 0x67, 0xF0, 0xF2, 0xF3}
modrm_plain = set()
for _low, _high in ((0x00, 0x03), (0x08, 0x0B), (0x10, 0x13), (0x18, 0x1B),
                    (0x20, 0x23), (0x28, 0x2B), (0x30, 0x33), (0x38, 0x3B),
                    (0x84, 0x8F), (0xD0, 0xD3), (0xD8, 0xDF)):
    modrm_plain.update(range(_low, _high + 1))
modrm_plain.update((0x63, 0xFE, 0xFF))
imm8_ops = {0x04, 0x0C, 0x14, 0x1C, 0x24, 0x2C, 0x34, 0x3C, 0x6A, 0xA8, 0xCD, 0xD4, 0xD5, 0xE4, 0xE5, 0xE6, 0xE7}
imm2_ops = {0x05, 0x0D, 0x15, 0x1D, 0x25, 0x2D, 0x35, 0x3D, 0xA9}
shortbranch_ops = set(range(0x70, 0x80)) | {0xEB} | set(range(0xE0, 0xE4))
no_operand_ops = {
    0x06, 0x07, 0x0E, 0x16, 0x17, 0x1E, 0x1F, 0x27, 0x2F, 0x37, 0x3F,
    0x60, 0x61, 0x6C, 0x6D, 0x6E, 0x6F, 0x90, 0x91, 0x92, 0x93, 0x94,
    0x95, 0x96, 0x97, 0x98, 0x99, 0x9B, 0x9C, 0x9D, 0x9E, 0x9F, 0xA4,
    0xA5, 0xA6, 0xA7, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE, 0xAF, 0xC3, 0xC9,
    0xCB, 0xCC, 0xCE, 0xCF, 0xD6, 0xD7, 0xEC, 0xED, 0xEE, 0xEF, 0xF1,
    0xF4, 0xF5, 0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD,
}
twobyte_nomodrm = {
    0x05, 0x06, 0x07, 0x08, 0x09, 0x0B, 0x0E, 0x30, 0x31, 0x32, 0x33,
    0x34, 0x35, 0x37, 0x77, 0xA0, 0xA1, 0xA2, 0xA8, 0xA9, 0xAA,
    0xC8, 0xC9, 0xCA, 0xCB, 0xCC, 0xCD, 0xCE, 0xCF,
}
twobyte_imm32 = set(range(0x80, 0x90))
twobyte_imm8 = {0x0F, 0x70, 0x71, 0x72, 0x73, 0xA4, 0xAC, 0xBA, 0xC2, 0xC4, 0xC5, 0xC6}
vex_imm8 = {0x70, 0x71, 0x72, 0x73, 0xC2, 0xC4, 0xC5, 0xC6}


def modrmadvance(data, index):
    if index >= len(data):
        return None
    byte = data[index]
    mod = byte >> 6
    reg = (byte >> 3) & 7
    rm = byte & 7
    pos = index + 1
    if mod == 3:
        return (pos, reg)
    if rm == 4:
        if pos >= len(data):
            return None
        sib = data[pos]
        pos += 1
        base = sib & 7
        if mod == 0:
            if base == 5:
                pos += 4
        elif mod == 1:
            pos += 1
        else:
            pos += 4
    else:
        if mod == 0:
            if rm == 5:
                pos += 4
        elif mod == 1:
            pos += 1
        else:
            pos += 4
    if pos > len(data):
        return None
    return (pos, reg)


def instructionlength(data, offset=0):
    n = len(data)
    i = offset
    if i < 0 or i >= n:
        return 0
    opsize = False
    addrsize = False
    rex = 0
    while i < n:
        byte = data[i]
        if byte in legacyprefixes:
            if byte == 0x66:
                opsize = True
            elif byte == 0x67:
                addrsize = True
            i += 1
            continue
        if 0x40 <= byte <= 0x4F:
            rex = byte
            i += 1
            continue
        break
    if i >= n:
        return 0
    rexw = bool(rex & 8)
    op = data[i]
    i += 1
    end = 0
    if op == 0x0F:
        if i >= n:
            return 0
        op2 = data[i]
        i += 1
        if op2 == 0x38:
            if i >= n:
                return 0
            i += 1
            res = modrmadvance(data, i)
            if res is None:
                return 0
            end = res[0]
        elif op2 == 0x3A:
            if i >= n:
                return 0
            i += 1
            res = modrmadvance(data, i)
            if res is None:
                return 0
            end = res[0] + 1
        elif op2 == 0x0F:
            res = modrmadvance(data, i)
            if res is None:
                return 0
            end = res[0] + 1
        elif op2 in twobyte_nomodrm:
            end = i
        elif op2 in twobyte_imm32:
            end = i + 4
        elif op2 in twobyte_imm8:
            res = modrmadvance(data, i)
            if res is None:
                return 0
            end = res[0] + 1
        else:
            res = modrmadvance(data, i)
            if res is None:
                return 0
            end = res[0]
        if end <= n and end > offset:
            return end - offset
        return 0
    if op == 0xC5:
        if i + 1 >= n:
            return 0
        vex2 = data[i]
        opx = data[i + 1]
        i += 2
        res = modrmadvance(data, i)
        if res is None:
            return 0
        end = res[0] + (1 if opx in vex_imm8 else 0)
        if end <= n and end > offset:
            return end - offset
        return 0
    if op == 0xC4:
        if i + 2 >= n:
            return 0
        vex2 = data[i]
        vex3 = data[i + 1]
        opx = data[i + 2]
        i += 3
        mapping = vex2 & 0x1F
        res = modrmadvance(data, i)
        if res is None:
            return 0
        extra = 0
        if mapping == 3:
            extra = 1
        elif mapping == 1 and opx in vex_imm8:
            extra = 1
        end = res[0] + extra
        if end <= n and end > offset:
            return end - offset
        return 0
    if op == 0x62:
        if i + 3 >= n:
            return 0
        p0 = data[i]
        opx = data[i + 3]
        i += 4
        mapping = p0 & 3
        res = modrmadvance(data, i)
        if res is None:
            return 0
        extra = 0
        if mapping == 3:
            extra = 1
        elif mapping == 1 and opx in vex_imm8:
            extra = 1
        end = res[0] + extra
        if end <= n and end > offset:
            return end - offset
        return 0
    if op in imm8_ops:
        end = i + 1
    elif op in imm2_ops:
        end = i + (2 if opsize and not rexw else 4)
    elif op == 0x68:
        end = i + (2 if opsize and not rexw else 4)
    elif op == 0x69 or op == 0x6B:
        res = modrmadvance(data, i)
        if res is None:
            return 0
        imm = 1 if op == 0x6B else (2 if opsize and not rexw else 4)
        end = res[0] + imm
    elif op in (0x80, 0x82, 0x83):
        res = modrmadvance(data, i)
        if res is None:
            return 0
        end = res[0] + 1
    elif op == 0x81:
        res = modrmadvance(data, i)
        if res is None:
            return 0
        end = res[0] + (2 if opsize and not rexw else 4)
    elif op in (0xC0, 0xC1, 0xC6):
        res = modrmadvance(data, i)
        if res is None:
            return 0
        end = res[0] + 1
    elif op == 0xC7:
        res = modrmadvance(data, i)
        if res is None:
            return 0
        end = res[0] + (2 if opsize and not rexw else 4)
    elif op == 0xF6:
        res = modrmadvance(data, i)
        if res is None:
            return 0
        end = res[0] + (1 if res[1] < 2 else 0)
    elif op == 0xF7:
        res = modrmadvance(data, i)
        if res is None:
            return 0
        end = res[0] + ((2 if opsize and not rexw else 4) if res[1] < 2 else 0)
    elif op in modrm_plain:
        res = modrmadvance(data, i)
        if res is None:
            return 0
        end = res[0]
    elif op in shortbranch_ops:
        end = i + 1
    elif op == 0xE8 or op == 0xE9:
        end = i + 4
    elif op in (0xC2, 0xCA):
        end = i + 2
    elif op == 0xC8:
        end = i + 3
    elif 0xA0 <= op <= 0xA3:
        end = i + (4 if addrsize else 8)
    elif 0xB0 <= op <= 0xB7:
        end = i + 1
    elif 0xB8 <= op <= 0xBF:
        end = i + (8 if rexw else 2 if opsize else 4)
    elif op in no_operand_ops:
        end = i
    elif 0x50 <= op <= 0x5F:
        end = i
    else:
        return 0
    if end <= n and end > offset:
        return end - offset
    return 0


def readprologue(mem, target, need=14, scan=64):
    raw = mem.readbytes(int(target), scan)
    if len(raw) < need:
        return (b"", 0)
    pos = 0
    while pos < need:
        size = instructionlength(raw, pos)
        if size <= 0:
            return (raw[:need], need)
        pos += size
        if pos > len(raw):
            return (raw[:need], need)
    return (raw[:pos], pos)


def enc_rex(w=0, r=0, x=0, b=0):
    value = 0x40
    if w:
        value |= 8
    if r:
        value |= 4
    if x:
        value |= 2
    if b:
        value |= 1
    return bytes([value])


def enc_memop(opcode, regfield, base, disp, prefix=b""):
    rex = enc_rex(1, 1 if regfield >= 8 else 0, 0, 1 if base >= 8 else 0)
    out = bytearray(prefix)
    out.extend(rex)
    out.append(opcode)
    if (base & 7) == 4:
        out.append(0x80 | ((regfield & 7) << 3) | 4)
        out.append(0x24)
    else:
        out.append(0x80 | ((regfield & 7) << 3) | (base & 7))
    out.extend(struct.pack("<i", int(disp)))
    return bytes(out)


def enc_movload(dst, base, disp):
    return enc_memop(0x8B, dst, base, disp)


def enc_movstore(base, disp, src):
    return enc_memop(0x89, src, base, disp)


def enc_lea(dst, base, disp):
    return enc_memop(0x8D, dst, base, disp)


def enc_movmemimm(base, disp, value):
    rex = enc_rex(1, 0, 0, 1 if base >= 8 else 0)
    out = bytearray(rex)
    out.append(0xC7)
    if (base & 7) == 4:
        out.append(0x80 | 4)
        out.append(0x24)
    else:
        out.append(0x80 | (base & 7))
    out.extend(struct.pack("<i", int(disp)))
    out.extend(struct.pack("<i", int(value)))
    return bytes(out)


def enc_movabs(reg, value):
    rex = enc_rex(1, 0, 0, 1 if reg >= 8 else 0)
    return rex + bytes([0xB8 + (reg & 7)]) + struct.pack("<Q", int(value) & mask64)


def enc_mov32(reg, value):
    rex = enc_rex(0, 0, 0, 1 if reg >= 8 else 0) if reg >= 8 else b""
    return rex + bytes([0xB8 + (reg & 7)]) + struct.pack("<I", int(value) & 0xFFFFFFFF)


def enc_push(reg):
    rex = enc_rex(0, 0, 0, 1 if reg >= 8 else 0) if reg >= 8 else b""
    return rex + bytes([0x50 + (reg & 7)])


def enc_pop(reg):
    rex = enc_rex(0, 0, 0, 1 if reg >= 8 else 0) if reg >= 8 else b""
    return rex + bytes([0x58 + (reg & 7)])


def enc_cmp_rr(rm_reg, reg):
    rex = enc_rex(1, 1 if reg >= 8 else 0, 0, 1 if rm_reg >= 8 else 0)
    return rex + bytes([0x39, 0xC0 | ((reg & 7) << 3) | (rm_reg & 7)])


def enc_cmp_mem_reg(base, disp, reg):
    rex = enc_rex(1, 1 if reg >= 8 else 0, 0, 1 if base >= 8 else 0)
    out = bytearray(rex)
    out.append(0x39)
    if (base & 7) == 4:
        out.append(0x80 | ((reg & 7) << 3) | 4)
        out.append(0x24)
    else:
        out.append(0x80 | ((reg & 7) << 3) | (base & 7))
    out.extend(struct.pack("<i", int(disp)))
    return bytes(out)


def enc_cmp_mem_imm(base, disp, value):
    rex = enc_rex(1, 0, 0, 1 if base >= 8 else 0)
    out = bytearray(rex)
    out.append(0x81)
    if (base & 7) == 4:
        out.append(0x80 | (7 << 3) | 4)
        out.append(0x24)
    else:
        out.append(0x80 | (7 << 3) | (base & 7))
    out.extend(struct.pack("<i", int(disp)))
    out.extend(struct.pack("<i", int(value)))
    return bytes(out)


def enc_cmpxchg(base, disp, reg):
    rex = enc_rex(1, 1 if reg >= 8 else 0, 0, 1 if base >= 8 else 0)
    out = bytearray(b"\xF0")
    out.extend(rex)
    out.extend(b"\x0F\xB1")
    if (base & 7) == 4:
        out.append(0x80 | ((reg & 7) << 3) | 4)
        out.append(0x24)
    else:
        out.append(0x80 | ((reg & 7) << 3) | (base & 7))
    out.extend(struct.pack("<i", int(disp)))
    return bytes(out)


def enc_lock_add(base, disp, value):
    rex = enc_rex(1, 0, 0, 1 if base >= 8 else 0)
    out = bytearray(b"\xF0")
    out.extend(rex)
    out.append(0x83)
    if (base & 7) == 4:
        out.append(0x80 | 4)
        out.append(0x24)
    else:
        out.append(0x80 | (base & 7))
    out.extend(struct.pack("<i", int(disp)))
    out.append(int(value) & 0xFF)
    return bytes(out)


def enc_or_rr(dst, src):
    rex = enc_rex(1, 1 if src >= 8 else 0, 0, 1 if dst >= 8 else 0)
    return rex + bytes([0x09, 0xC0 | ((src & 7) << 3) | (dst & 7)])


def enc_dec32(reg):
    rex = enc_rex(0, 0, 0, 1 if reg >= 8 else 0) if reg >= 8 else b""
    return rex + bytes([0xFF, 0xC8 | (reg & 7)])


def enc_movload32(dst, base, disp):
    rex = enc_rex(0, 1 if dst >= 8 else 0, 0, 1 if base >= 8 else 0)
    out = bytearray(rex)
    out.append(0x8B)
    if (base & 7) == 4:
        out.append(0x80 | ((dst & 7) << 3) | 4)
        out.append(0x24)
    else:
        out.append(0x80 | ((dst & 7) << 3) | (base & 7))
    out.extend(struct.pack("<i", int(disp)))
    return bytes(out)


def enc_movrr(dst, src):
    rex = enc_rex(1, 1 if src >= 8 else 0, 0, 1 if dst >= 8 else 0)
    return rex + bytes([0x89, 0xC0 | ((src & 7) << 3) | (dst & 7)])


def enc_test_rr(a, b):
    rex = enc_rex(1, 1 if b >= 8 else 0, 0, 1 if a >= 8 else 0)
    return rex + bytes([0x85, 0xC0 | ((b & 7) << 3) | (a & 7)])


def enc_add_imm8(dst, value):
    rex = enc_rex(1, 0, 0, 1 if dst >= 8 else 0)
    return rex + bytes([0x83, 0xC0 | (dst & 7), int(value) & 0xFF])


def enc_shr_imm8(dst, value):
    rex = enc_rex(1, 0, 0, 1 if dst >= 8 else 0)
    return rex + bytes([0xC1, 0xC0 | (5 << 3) | (dst & 7), int(value) & 0xFF])


def enc_call_reg(reg):
    rex = enc_rex(0, 0, 0, 1 if reg >= 8 else 0) if reg >= 8 else b""
    return rex + bytes([0xFF, 0xD0 | (reg & 7)])


def enc_call_mem(base, disp):
    rex = enc_rex(0, 0, 0, 1 if base >= 8 else 0)
    out = bytearray(rex)
    out.append(0xFF)
    if (base & 7) == 4:
        out.append(0x80 | (2 << 3) | 4)
        out.append(0x24)
    else:
        out.append(0x80 | (2 << 3) | (base & 7))
    out.extend(struct.pack("<i", int(disp)))
    return bytes(out)


def enc_mov32rr(dst, src):
    rex = enc_rex(0, 1 if src >= 8 else 0, 0, 1 if dst >= 8 else 0)
    out = bytearray(rex)
    out.append(0x89)
    out.append(0xC0 | ((src & 7) << 3) | (dst & 7))
    return bytes(out)


def enc_add_rr(dst, src):
    rex = enc_rex(1, 1 if src >= 8 else 0, 0, 1 if dst >= 8 else 0)
    return rex + bytes([0x01, 0xC0 | ((src & 7) << 3) | (dst & 7)])


def enc_sub_rr(dst, src):
    rex = enc_rex(1, 1 if src >= 8 else 0, 0, 1 if dst >= 8 else 0)
    return rex + bytes([0x29, 0xC0 | ((src & 7) << 3) | (dst & 7)])


def enc_test_al():
    return b"\x84\xC0"


def enc_ret():
    return b"\xC3"


def enc_jmpabs(address):
    return b"\xFF\x25\x00\x00\x00\x00" + struct.pack("<Q", int(address) & mask64)


def jmp14(address):
    return enc_jmpabs(address)


def handlerstub(slotaddr, targetaddr=0, spin=None, trampolineaddr=0, magic=None):
    if spin is None:
        spin = spin_default
    spin = max(1, int(spin))
    if magic is None:
        magic = slot_magic_value
    buf = bytearray()
    labels = {}
    fixups = []

    def put(data):
        buf.extend(data)

    def mark(name):
        labels[name] = len(buf)

    def jmp_label(name):
        put(b"\xE9")
        fixups.append((len(buf), name))
        put(b"\x00\x00\x00\x00")

    def jcc_label(code, name):
        put(b"\x0F" + bytes([code]))
        fixups.append((len(buf), name))
        put(b"\x00\x00\x00\x00")

    def copy_overrides():
        for name in slot_reg_names:
            if name == "rsp":
                continue
            put(enc_movload(1, 2, slot_override_offsets[name]))
            put(enc_movstore(4, stack_slots[name], 1))

    def pop_frame():
        for name in ("r15", "r14", "r13", "r12", "r11", "r10", "r9", "r8",
                     "rdi", "rsi", "rbp", "rbx", "rdx", "rcx", "rax"):
            put(enc_pop(regnum[name]))
        put(b"\x9D")

    put(b"\x9C")
    for name in ("rax", "rcx", "rdx", "rbx", "rbp", "rsi", "rdi",
                 "r8", "r9", "r10", "r11", "r12", "r13", "r14", "r15"):
        put(enc_push(regnum[name]))
    put(enc_movabs(2, int(slotaddr) & mask64))
    put(enc_movload(1, 2, slot_magic))
    put(enc_movabs(0, int(magic) & mask64))
    put(enc_cmp_rr(1, 0))
    jcc_label(0x85, "fail_restore")
    put(b"\x31\xC0")
    put(b"\xB9\x01\x00\x00\x00")
    put(enc_cmpxchg(2, slot_state, 1))
    jcc_label(0x85, "fail_restore")
    put(enc_lock_add(2, slot_sequence, 1))
    put(enc_movload(9, 2, slot_sequence))
    for offset in (slot_packetid, slot_length, slot_decision,
                   slot_blocked, slot_retval, slot_regs_override):
        put(enc_movmemimm(2, offset, 0))
    put(enc_movload(1, 4, frame_flags))
    put(enc_movstore(2, slot_flags, 1))
    for name in slot_reg_names:
        if name == "rsp":
            continue
        put(enc_movload(1, 4, stack_slots[name]))
        put(enc_movstore(2, slot_reg_offsets[name], 1))
    put(enc_lea(1, 4, frame_size))
    put(enc_movstore(2, slot_reg_offsets["rsp"], 1))
    put(enc_movmemimm(2, slot_pending, 1))
    put(enc_movmemimm(2, slot_state, state_waiting))
    put(enc_mov32(8, int(spin) & 0xFFFFFFFF))
    mark("wait")
    put(enc_cmp_mem_reg(2, slot_replytoken, 9))
    jcc_label(0x84, "decided")
    put(b"\xF3\x90")
    put(enc_dec32(8))
    jcc_label(0x85, "wait")
    put(enc_movmemimm(2, slot_state, state_idle))
    put(enc_movmemimm(2, slot_pending, 0))
    jmp_label("restore_orig")
    mark("decided")
    put(enc_movload(0, 2, slot_decision))
    put(enc_movload(1, 2, slot_blocked))
    put(enc_or_rr(0, 1))
    jcc_label(0x85, "block_path")
    put(enc_cmp_mem_imm(2, slot_regs_override, 0))
    jcc_label(0x84, "pass_finish")
    copy_overrides()
    mark("pass_finish")
    put(enc_movmemimm(2, slot_state, state_idle))
    put(enc_movmemimm(2, slot_pending, 0))
    jmp_label("restore_orig")
    mark("block_path")
    put(enc_cmp_mem_imm(2, slot_regs_override, 0))
    jcc_label(0x84, "block_nooverride")
    copy_overrides()
    mark("block_nooverride")
    put(enc_movload(1, 2, slot_retval))
    put(enc_movstore(4, stack_slots["rax"], 1))
    put(enc_movmemimm(2, slot_state, state_idle))
    put(enc_movmemimm(2, slot_pending, 0))
    pop_frame()
    put(b"\xC3")
    mark("fail_restore")
    jmp_label("restore_orig")
    mark("restore_orig")
    pop_frame()
    put(enc_jmpabs(trampolineaddr))
    for pos, labelname in fixups:
        target = labels.get(labelname)
        if target is None:
            raise ValueError("missing label " + labelname)
        disp = target - (pos + 4)
        struct.pack_into("<i", buf, pos, disp)
    return bytes(buf)


stubsaveorder = ("rax", "rcx", "rdx", "rbx", "rbp", "rsi", "rdi",
                 "r8", "r9", "r10", "r11", "r12", "r13", "r14", "r15")
stubpoporder = ("r15", "r14", "r13", "r12", "r11", "r10", "r9", "r8",
                "rdi", "rsi", "rbp", "rbx", "rdx", "rcx", "rax")
canonicalcap = 0x800000000000


def fastcapturestub(slotaddr, layout="bs", srcreg="rdx", vtableaddr=0,
                    maxsize=1024, magic=None, trampolineaddr=0):
    if magic is None:
        magic = slot_magic_value
    if isinstance(srcreg, str):
        srcoffset = stack_slots.get(srcreg, stack_slots["rdx"])
    else:
        srcoffset = stack_slots["rdx"]
        for name in stack_slots:
            if regnum.get(name, -1) == int(srcreg):
                srcoffset = stack_slots[name]
                break
    buf = bytearray()
    labels = {}
    fixups = []

    def put(data):
        buf.extend(data)

    def mark(name):
        labels[name] = len(buf)

    def jmp_label(name):
        put(b"\xE9")
        fixups.append((len(buf), name))
        put(b"\x00\x00\x00\x00")

    def jcc_label(code, name):
        put(b"\x0F" + bytes([code]))
        fixups.append((len(buf), name))
        put(b"\x00\x00\x00\x00")

    def guard(reg, target="skip_unlock"):
        put(enc_movabs(8, canonicalcap & mask64))
        put(enc_cmp_rr(reg, 8))
        jcc_label(0x83, target)
        put(enc_mov32(8, 0x10000))
        put(enc_cmp_rr(reg, 8))
        jcc_label(0x82, target)

    put(b"\x9C")
    for name in stubsaveorder:
        put(enc_push(regnum[name]))
    put(enc_movabs(2, int(slotaddr) & mask64))
    put(enc_movload(1, 2, slot_magic))
    put(enc_movabs(0, int(magic) & mask64))
    put(enc_cmp_rr(1, 0))
    jcc_label(0x85, "restore_orig")
    put(b"\x31\xC0")
    put(enc_mov32(1, 1))
    put(enc_cmpxchg(2, slot_state, 1))
    jcc_label(0x85, "restore_orig")
    put(enc_movload(1, 4, frame_flags))
    put(enc_movstore(2, slot_flags, 1))
    for name in slot_reg_names:
        if name == "rsp":
            continue
        put(enc_movload(1, 4, stack_slots[name]))
        put(enc_movstore(2, slot_reg_offsets[name], 1))
    put(enc_lea(1, 4, frame_size))
    put(enc_movstore(2, slot_reg_offsets["rsp"], 1))
    put(enc_movrr(13, 2))
    if layout == "probe":
        put(enc_lock_add(13, slot_sequence, 1))
        put(enc_movmemimm(13, slot_state, 0))
        jmp_label("restore_orig")
        mark("skip_unlock")
        put(enc_movmemimm(13, slot_state, 0))
    elif layout == "bsprobe":
        put(enc_movload(10, 4, srcoffset))
        put(enc_test_rr(10, 10))
        jcc_label(0x84, "skip_unlock")
        guard(10)
        put(enc_movload(10, 10, 0))
        put(enc_test_rr(10, 10))
        jcc_label(0x84, "skip_unlock")
        guard(10)
        put(enc_movstore(13, slot_packetid, 10))
        put(enc_mov32(11, 0x100))
        put(enc_movstore(13, slot_length, 11))
        put(enc_lea(7, 13, slot_payload))
        put(enc_movrr(6, 10))
        put(enc_movrr(1, 11))
        put(b"\xF3\xA4")
        put(enc_lock_add(13, slot_sequence, 1))
        put(enc_movmemimm(13, slot_state, 0))
        jmp_label("restore_orig")
        mark("skip_unlock")
        put(enc_movmemimm(13, slot_state, 0))
    elif layout == "message":
        put(enc_movload(10, 4, srcoffset))
        put(enc_test_rr(10, 10))
        jcc_label(0x84, "skip_unlock")
        guard(10)
        put(enc_movload(11, 10, 0x18))
        put(enc_test_rr(11, 11))
        jcc_label(0x84, "skip_unlock")
        put(enc_mov32(8, int(maxsize)))
        put(enc_cmp_rr(11, 8))
        jcc_label(0x86, "size_ok")
        put(enc_movrr(11, 8))
        mark("size_ok")
        put(enc_movload(9, 10, 0x10))
        put(enc_test_rr(9, 9))
        jcc_label(0x84, "skip_unlock")
        guard(9)
        put(enc_movstore(13, slot_length, 11))
        put(enc_lea(7, 13, slot_payload))
        put(enc_movrr(6, 9))
        put(enc_movrr(1, 11))
        put(b"\xF3\xA4")
        put(enc_lock_add(13, slot_sequence, 1))
        put(enc_movmemimm(13, slot_state, 0))
        jmp_label("restore_orig")
        mark("skip_unlock")
        put(enc_movmemimm(13, slot_state, 0))
    elif layout == "netstream":
        put(enc_movload(10, 4, srcoffset))
        put(enc_test_rr(10, 10))
        jcc_label(0x84, "skip_unlock")
        guard(10)
        put(enc_movload(10, 10, 0))
        put(enc_test_rr(10, 10))
        jcc_label(0x84, "skip_unlock")
        guard(10)
        if vtableaddr:
            put(enc_movload(0, 10, 0))
            put(enc_movabs(8, int(vtableaddr) & mask64))
            put(enc_cmp_rr(0, 8))
            jcc_label(0x85, "skip_unlock")
        put(enc_movload(9, 10, 0x10))
        put(enc_movload32(11, 10, 0x30))
        put(enc_test_rr(11, 11))
        jcc_label(0x84, "skip_unlock")
        put(enc_mov32(8, int(maxsize)))
        put(enc_cmp_rr(11, 8))
        jcc_label(0x86, "netstream_size_ok")
        put(enc_movrr(11, 8))
        mark("netstream_size_ok")
        put(enc_test_rr(9, 9))
        jcc_label(0x84, "skip_unlock")
        guard(9)
        put(enc_movstore(13, slot_length, 11))
        put(enc_lea(7, 13, slot_payload))
        put(enc_movrr(6, 9))
        put(enc_movrr(1, 11))
        put(b"\xF3\xA4")
        put(enc_lock_add(13, slot_sequence, 1))
        put(enc_movmemimm(13, slot_state, 0))
        jmp_label("restore_orig")
        mark("skip_unlock")
        put(enc_movmemimm(13, slot_state, 0))
    elif layout == "bitstream":
        put(enc_movload(12, 4, srcoffset))
        put(enc_test_rr(12, 12))
        jcc_label(0x84, "skip_unlock")
        guard(12)
        put(enc_movload(12, 12, 0))
        put(enc_test_rr(12, 12))
        jcc_label(0x84, "skip_unlock")
        guard(12)
        if vtableaddr:
            put(enc_movload(0, 12, 0))
            put(enc_movabs(8, int(vtableaddr) & mask64))
            put(enc_cmp_rr(0, 8))
            jcc_label(0x85, "skip_unlock")
        put(enc_movrr(7, 12))
        put(enc_movload(0, 12, 0))
        put(enc_push(0))
        put(enc_call_mem(0, 0x18))
        put(enc_mov32rr(14, 0))
        put(enc_pop(0))
        put(enc_test_rr(14, 14))
        jcc_label(0x84, "skip_unlock")
        put(enc_mov32(8, int(maxsize)))
        put(enc_cmp_rr(14, 8))
        jcc_label(0x86, "bitstream_size_ok")
        put(enc_movrr(14, 8))
        mark("bitstream_size_ok")
        put(enc_movrr(7, 12))
        put(enc_movload(0, 12, 0))
        put(enc_push(0))
        put(enc_call_mem(0, 0x10))
        put(enc_movrr(15, 0))
        put(enc_pop(0))
        put(enc_test_rr(15, 15))
        jcc_label(0x84, "skip_unlock")
        guard(15)
        put(enc_movstore(13, slot_length, 14))
        put(enc_lea(7, 13, slot_payload))
        put(enc_movrr(6, 15))
        put(enc_movrr(1, 14))
        put(b"\xF3\xA4")
        put(enc_lock_add(13, slot_sequence, 1))
        put(enc_movmemimm(13, slot_state, 0))
        jmp_label("restore_orig")
        mark("skip_unlock")
        put(enc_movmemimm(13, slot_state, 0))
    elif layout == "recvdrain":
        put(enc_movrr(12, 7))
        for item in ("rax", "rcx", "rdx", "rsi", "rdi", "r8", "r9", "r10", "r11"):
            put(enc_movload(regnum[item], 4, stack_slots[item]))
        put(enc_movabs(11, int(trampolineaddr) & mask64))
        put(enc_push(11))
        put(enc_call_mem(4, 0))
        put(enc_pop(11))
        put(enc_movrr(3, 0))
        put(enc_movload(14, 12, 0x00))
        put(enc_movload(15, 12, 0x08))
        put(enc_cmp_rr(14, 15))
        jcc_label(0x83, "finish_unlock")
        put(enc_test_rr(14, 14))
        jcc_label(0x84, "finish_unlock")
        guard(14, "finish_unlock")
        put(enc_test_rr(15, 15))
        jcc_label(0x84, "finish_unlock")
        guard(15, "finish_unlock")
        put(enc_movload32(0, 14, 0x40))
        put(enc_test_al())
        jcc_label(0x84, "plain_item")
        put(enc_movload(9, 14, 0x20))
        put(enc_movload(11, 14, 0x28))
        jmp_label("have_item")
        mark("plain_item")
        put(enc_movload(9, 14, 0x08))
        put(enc_movload(11, 14, 0x10))
        put(enc_sub_rr(11, 9))
        mark("have_item")
        put(enc_movload(8, 14, 0x48))
        put(enc_add_rr(9, 8))
        put(enc_sub_rr(11, 8))
        put(enc_test_rr(11, 11))
        jcc_label(0x84, "finish_unlock")
        put(enc_mov32(8, int(maxsize)))
        put(enc_cmp_rr(11, 8))
        jcc_label(0x86, "recv_size_ok")
        put(enc_movrr(11, 8))
        mark("recv_size_ok")
        put(enc_test_rr(9, 9))
        jcc_label(0x84, "finish_unlock")
        guard(9, "finish_unlock")
        put(enc_movstore(13, slot_length, 11))
        put(enc_lea(7, 13, slot_payload))
        put(enc_movrr(6, 9))
        put(enc_movrr(1, 11))
        put(b"\xF3\xA4")
        put(enc_lock_add(13, slot_sequence, 1))
        mark("finish_unlock")
        put(enc_movmemimm(13, slot_state, 0))
        put(enc_movrr(0, 3))
        for name in stubpoporder:
            put(enc_pop(regnum[name]))
        put(b"\x9D")
        put(enc_ret())
        mark("skip_unlock")
        put(enc_movmemimm(13, slot_state, 0))
        mark("restore_orig")
        for name in stubpoporder:
            put(enc_pop(regnum[name]))
        put(b"\x9D")
        put(enc_jmpabs(int(trampolineaddr)))
    else:
        put(enc_movload(10, 4, srcoffset))
        put(enc_test_rr(10, 10))
        jcc_label(0x84, "skip_unlock")
        guard(10)
        if layout == "bs":
            put(enc_movload(10, 10, 0))
            put(enc_test_rr(10, 10))
            jcc_label(0x84, "skip_unlock")
            guard(10)
            if vtableaddr:
                put(enc_movload(1, 10, 0))
                put(enc_movabs(8, int(vtableaddr) & mask64))
                put(enc_cmp_rr(1, 8))
                jcc_label(0x85, "skip_unlock")
            put(enc_movload32(11, 10, 0x0C))
            put(enc_add_imm8(11, 7))
            put(enc_shr_imm8(11, 3))
            put(enc_movload(9, 10, 0x18))
        else:
            put(enc_movload32(11, 10, 0x30))
            put(enc_movload(9, 10, 0x38))
        put(enc_test_rr(11, 11))
        jcc_label(0x84, "skip_unlock")
        put(enc_mov32(8, int(maxsize)))
        put(enc_cmp_rr(11, 8))
        jcc_label(0x86, "size_ok")
        put(enc_movrr(11, 8))
        mark("size_ok")
        put(enc_test_rr(9, 9))
        jcc_label(0x84, "skip_unlock")
        guard(9)
        put(enc_movstore(13, slot_length, 11))
        put(enc_lea(7, 13, slot_payload))
        put(enc_movrr(6, 9))
        put(enc_movrr(1, 11))
        put(b"\xF3\xA4")
        put(enc_lock_add(13, slot_sequence, 1))
        put(enc_movmemimm(13, slot_state, 0))
        jmp_label("restore_orig")
        mark("skip_unlock")
        put(enc_movmemimm(13, slot_state, 0))
    if layout != "recvdrain":
        mark("restore_orig")
        for name in stubpoporder:
            put(enc_pop(regnum[name]))
        put(b"\x9D")
        put(enc_jmpabs(int(trampolineaddr)))
    for pos, labelname in fixups:
        target = labels.get(labelname)
        if target is None:
            raise ValueError("missing label " + labelname)
        disp = target - (pos + 4)
        struct.pack_into("<i", buf, pos, disp)
    return bytes(buf)


class messageslot:
    def __init__(self, mem, block):
        self.mem = mem
        self.block = block
        self.address = int(block)
        self.size = slot_size

    def __int__(self):
        return self.address

    def __index__(self):
        return self.address

    def read(self, offset, size):
        return self.mem.readbytes(self.address + int(offset), int(size))

    def write(self, offset, data):
        payload = bytes(data)
        if not payload:
            return True
        return bool(self.mem.writebytes(self.address + int(offset), payload))

    def readfield(self, offset):
        raw = self.read(offset, 8)
        if len(raw) < 8:
            return 0
        return struct.unpack_from("<Q", raw, 0)[0]

    def writefield(self, offset, value):
        return self.write(offset, struct.pack("<Q", int(value) & mask64))

    def initialize(self, target=0):
        ok = self.block.write(b"\x00" * slot_size)
        ok = self.writefield(slot_magic, slot_magic_value) and ok
        ok = self.writefield(slot_target, int(target or 0)) and ok
        return ok

    def header(self):
        raw = self.read(0, slot_snapshot)
        if len(raw) < slot_snapshot:
            return None
        result = {}
        result["magic"] = struct.unpack_from("<Q", raw, slot_magic)[0]
        result["state"] = struct.unpack_from("<Q", raw, slot_state)[0]
        result["pending"] = struct.unpack_from("<Q", raw, slot_pending)[0]
        result["sequence"] = struct.unpack_from("<Q", raw, slot_sequence)[0]
        result["flags"] = struct.unpack_from("<Q", raw, slot_flags)[0]
        result["target"] = struct.unpack_from("<Q", raw, slot_target)[0]
        result["trampoline"] = struct.unpack_from("<Q", raw, slot_trampoline)[0]
        result["packetid"] = struct.unpack_from("<Q", raw, slot_packetid)[0]
        result["length"] = struct.unpack_from("<Q", raw, slot_length)[0]
        result["decision"] = struct.unpack_from("<Q", raw, slot_decision)[0]
        result["blocked"] = struct.unpack_from("<Q", raw, slot_blocked)[0]
        result["retval"] = struct.unpack_from("<Q", raw, slot_retval)[0]
        result["replytoken"] = struct.unpack_from("<Q", raw, slot_replytoken)[0]
        result["regs_override"] = struct.unpack_from("<Q", raw, slot_regs_override)[0]
        return result

    def snapshot(self):
        raw = self.read(slot_snapshot, 128)
        if len(raw) < 128:
            return None
        return {
            name: struct.unpack_from("<Q", raw, slot_reg_offsets[name] - slot_snapshot)[0]
            for name in slot_reg_names
        }

    def payload(self):
        length = self.readfield(slot_length)
        if not length or length > slot_payload_size:
            return b""
        raw = self.read(slot_payload, length)
        return raw if len(raw) == length else b""

    def respond(self, token, blocked=False, retval=0, regs=None, packetid=None,
                length=None, payload=None, decision=None):
        if packetid is not None:
            if not self.writefield(slot_packetid, packetid):
                return False
        if payload is not None:
            body = bytes(payload)
            if len(body) > slot_payload_size:
                body = body[:slot_payload_size]
            if not self.write(slot_payload, body):
                return False
            if length is None:
                length = len(body)
        if length is not None:
            if not self.writefield(slot_length, length):
                return False
        if decision is None:
            decisionval = 1 if blocked else 0
        else:
            decisionval = 1 if int(decision) else 0
        if not self.writefield(slot_decision, decisionval):
            return False
        if not self.writefield(slot_blocked, decisionval):
            return False
        if not self.writefield(slot_retval, int(retval) & mask64):
            return False
        if regs:
            base = self.snapshot()
            if base is None:
                return False
            merged = dict(base)
            for name, value in regs.items():
                if name in merged:
                    merged[name] = int(value) & mask64
            blob = bytearray(128)
            for name in slot_reg_names:
                offset = slot_reg_offsets[name] - slot_snapshot
                struct.pack_into("<Q", blob, offset, merged[name] & mask64)
            if not self.write(slot_override, bytes(blob)):
                return False
            if not self.writefield(slot_regs_override, 1):
                return False
        else:
            if not self.writefield(slot_regs_override, 0):
                return False
        if token is not None:
            if not self.writefield(slot_replytoken, int(token) & mask64):
                return False
        return True


def allocslot(mem, target=0):
    block = allocdata(mem, slot_size)
    if block is None:
        return None
    slot = messageslot(mem, block)
    if not slot.initialize(target=target):
        block.free()
        return None
    return slot


class hookhandle:
    def __init__(self, mem, target, handleraddr, trampolineaddr, original, savedlen, slotaddr=0):
        self.mem = mem
        self.target = int(target)
        self.handler = int(handleraddr)
        self.trampoline = int(trampolineaddr)
        self.original = bytes(original)
        self.savedlen = int(savedlen)
        self.slotaddr = int(slotaddr)
        self.active = True
        self.codeblock = None
        self.trampolineblock = None
        self.slotblock = None
        self.slot = None
        self.entry = None

    def remove(self):
        return removehook(self)

    def free(self):
        if self.active:
            return False
        ok = True
        for block in (self.codeblock, self.trampolineblock, self.slotblock):
            if block is not None:
                try:
                    ok = bool(block.free()) and ok
                except Exception:
                    ok = False
        return ok


def codepagewritable(mem, target, size=16):
    target = int(target)
    if not target:
        return False
    span = max(int(size), 16)
    if makeexec(mem, target, span, 7):
        return True
    mapper = libcaddr(mem, "mmap")
    if not mapper:
        return False
    start = target & ~pagealign
    end = (target + span + pagealign) & ~pagealign
    for page in range(start, end, pagesize):
        raw = mem.readbytes(page, pagesize)
        if len(raw) < pagesize:
            return False
        ok, value = callnative(mem, mapper, [page, pagesize, 7, 0x32, mask64, 0], timeout=20000)
        if not ok:
            return False
        if (int(value) & mask64) != page:
            return False
        if not mem.writebytes(page, raw):
            return False
    return True


def textperms(mem, address):
    pid = int(getattr(mem, "pid", 0) or 0)
    if not pid or not address:
        return 7
    for start, end, perm, offset, path in mapsfor(pid):
        if start <= int(address) < end:
            value = 0
            if "r" in perm:
                value |= 1
            if "w" in perm:
                value |= 2
            if "x" in perm:
                value |= 4
            return value
    return 7


def installhook(mem, target, handleraddr, trampolineaddr=0, slotaddr=0,
                prologue=None, linkpointer=0):
    if mem is None or not mem.valid():
        return None
    if not target or not handleraddr:
        return None
    if prologue is None:
        original, savedlen = readprologue(mem, target)
    else:
        original, savedlen = prologue
    if not original or savedlen < 14:
        return None
    trampolineblock = None
    trampbytes = bytes(original[:savedlen]) + jmp14(int(target) + int(savedlen))
    if not trampolineaddr:
        trampolineblock = alloccode(mem, max(pagesize, len(trampbytes)))
        if trampolineblock is None:
            return None
        trampolineaddr = int(trampolineblock)
    if not mem.writebytes(int(trampolineaddr), trampbytes):
        if trampolineblock is not None:
            trampolineblock.free()
        return None
    if mem.readbytes(int(trampolineaddr), len(trampbytes)) != trampbytes:
        if trampolineblock is not None:
            trampolineblock.free()
        return None
    if linkpointer:
        if not mem.writebytes(int(handleraddr) + int(linkpointer),
                              struct.pack("<Q", int(trampolineaddr) & mask64)):
            if trampolineblock is not None:
                trampolineblock.free()
            return None
    if slotaddr:
        mem.writebytes(int(slotaddr) + slot_target, struct.pack("<Q", int(target) & mask64))
        mem.writebytes(int(slotaddr) + slot_trampoline,
                       struct.pack("<Q", int(trampolineaddr) & mask64))
    patch = jmp14(int(handleraddr))
    saved = mem.readbytes(int(target), len(original))
    perms = textperms(mem, int(target))
    codepagewritable(mem, int(target), max(len(patch), 16))
    if not mem.writebytes(int(target), patch):
        if trampolineblock is not None:
            trampolineblock.free()
        return None
    if mem.readbytes(int(target), len(patch)) != patch:
        if saved:
            mem.writebytes(int(target), saved)
        makeexec(mem, int(target), max(len(patch), 16), perms)
        if trampolineblock is not None:
            trampolineblock.free()
        return None
    makeexec(mem, int(target), max(len(patch), 16), perms)
    handle = hookhandle(mem, target, handleraddr, trampolineaddr, original, savedlen, slotaddr)
    handle.trampolineblock = trampolineblock
    return handle


def removehook(handle):
    if handle is None:
        return False
    if not handle.active:
        return False
    mem = handle.mem
    if mem is None or not mem.valid():
        handle.active = False
        return False
    perms = textperms(mem, int(handle.target))
    codepagewritable(mem, int(handle.target), max(len(handle.original), 16))
    if not mem.writebytes(handle.target, handle.original):
        return False
    if mem.readbytes(handle.target, len(handle.original)) != handle.original:
        return False
    makeexec(mem, int(handle.target), max(len(handle.original), 16), perms)
    handle.active = False
    service.unregister(handle)
    if handle in activehooks:
        activehooks.remove(handle)
    return True


def hookfunction(mem, target, callback=None, direction="send", decoder=None,
                 spin=None, slot=None, autopass=True, blockretval=0,
                 fast=False, layout="bs", srcreg="rdx", vtableaddr=0,
                 maxsize=1024):
    if mem is None or not mem.valid() or not target:
        return None
    original, savedlen = readprologue(mem, target)
    if not original or savedlen < 14:
        return None
    owns_slot = False
    code = alloccode(mem, pagesize)
    if code is None:
        return None
    handleraddr = int(code)
    trampolineaddr = handleraddr + 0xC00
    if slot is None:
        slot = allocslot(mem, target=target)
        if slot is None:
            code.free()
            return None
        owns_slot = True
    if fast:
        stub = fastcapturestub(int(slot), layout=layout, srcreg=srcreg,
                               vtableaddr=vtableaddr, maxsize=maxsize,
                               trampolineaddr=trampolineaddr)
    else:
        stub = handlerstub(int(slot), target, spin=spin, trampolineaddr=trampolineaddr)
    if len(stub) > 0xC00:
        code.free()
        if owns_slot:
            slot.block.free()
        return None
    if not slot.writefield(slot_magic, slot_magic_value):
        code.free()
        if owns_slot:
            slot.block.free()
        return None
    if not slot.writefield(slot_target, int(target)):
        code.free()
        if owns_slot:
            slot.block.free()
        return None
    if not slot.writefield(slot_trampoline, int(trampolineaddr)):
        code.free()
        if owns_slot:
            slot.block.free()
        return None
    if not code.write(stub, 0):
        code.free()
        if owns_slot:
            slot.block.free()
        return None
    prologue = (original, savedlen)
    handle = installhook(mem, target, handleraddr, trampolineaddr=trampolineaddr,
                         slotaddr=int(slot), prologue=prologue)
    if handle is None:
        code.free()
        if owns_slot:
            slot.block.free()
        return None
    handle.codeblock = code
    handle.slot = slot
    handle.slotblock = slot.block
    handle.entry = service.register(handle, callback=callback, direction=direction,
                                    decoder=decoder, autopass=autopass,
                                    blockretval=blockretval, fast=fast)
    activehooks.append(handle)
    return handle


class capture:
    def __init__(self, entry, token, slotseq):
        self.entry = entry
        self.slot = entry.slot
        self.mem = entry.mem
        self.token = int(token)
        self.slotseq = int(slotseq)
        self.sequence = int(slotseq)
        self.regs = {}
        self.flags = 0
        self.packetid = 0
        self.length = 0
        self.delivered = False
        self.slotaddr = entry.slot.address
        self.captured = None

    def read(self, address, size):
        return self.mem.readbytes(int(address), int(size))

    def write(self, address, data):
        return bool(self.mem.writebytes(int(address), bytes(data)))

    def payload(self):
        if self.captured is not None:
            return self.captured
        return self.slot.payload()


class hookentry:
    def __init__(self, handle, callback=None, direction="send", decoder=None,
                 autopass=True, blockretval=0, fast=False):
        self.handle = handle
        self.mem = handle.mem
        self.slot = handle.slot
        self.callback = callback
        self.direction = direction if direction in ("send", "receive") else "send"
        self.decoder = decoder
        self.autopass = autopass
        self.blockretval = int(blockretval) & mask64
        self.capture = None
        self.lasterror = ""
        self.active = True
        self.fast = bool(fast)
        self.lastseq = 0


class hookservice:
    def __init__(self):
        self.lock = threading.RLock()
        self.mem = None
        self.entries = {}
        self.pending = {}
        self.events = deque()
        self.eventsmax = 512
        self.tokencounter = 0
        self.running = False
        self.thread = None
        self.interval = 0.0015
        self.lastpoll = 0.0
        self.lua_window = 0.4
        self.lastscanerror = ""
        self.raknetinstalled = 0

    def attach(self, mem):
        if mem is None:
            return
        oldpid = getattr(self.mem, "pid", 0) if self.mem is not None else 0
        newpid = getattr(mem, "pid", 0) or 0
        if oldpid != newpid:
            self.entries.clear()
            self.pending.clear()
            self.events.clear()
        self.mem = mem

    def newtoken(self):
        self.tokencounter += 1
        return self.tokencounter

    def register(self, handle, callback=None, direction="send", decoder=None,
                 autopass=True, blockretval=0, fast=False):
        with self.lock:
            self.attach(handle.mem)
            entry = hookentry(handle, callback=callback, direction=direction,
                              decoder=decoder, autopass=autopass,
                              blockretval=blockretval, fast=fast)
            self.entries[handle.slot.address] = entry
            self.ensure()
            return entry

    def unregister(self, handle):
        entry = getattr(handle, "entry", None)
        if entry is None:
            return
        with self.lock:
            if self.entries.get(entry.slot.address) is entry:
                self.entries.pop(entry.slot.address, None)
            entry.active = False
            if entry.capture is not None:
                self.dropcapture(entry.capture)

    def dropcapture(self, cap):
        entry = cap.entry
        if entry.capture is cap:
            entry.capture = None
        if self.pending.get(cap.token) is cap:
            self.pending.pop(cap.token, None)

    def ensure(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()

    def loop(self):
        while self.running:
            try:
                with self.lock:
                    if self.entries:
                        self.scan()
            except Exception as problem:
                self.lastscanerror = type(problem).__name__ + ": " + str(problem)
            time.sleep(self.interval if self.entries else 0.05)

    def scan(self):
        if self.mem is None or not self.mem.valid():
            return
        for entry in list(self.entries.values()):
            if not entry.active:
                continue
            if entry.fast:
                self.scanfast(entry)
                continue
            slot = entry.slot
            raw = slot.read(0, slot_snapshot + 0x80)
            if len(raw) < slot_snapshot + 0x80:
                continue
            magic = struct.unpack_from("<Q", raw, slot_magic)[0]
            if magic != slot_magic_value:
                continue
            state = struct.unpack_from("<Q", raw, slot_state)[0]
            seq = struct.unpack_from("<Q", raw, slot_sequence)[0]
            existing = entry.capture
            if existing is not None:
                if state != state_waiting or existing.slotseq != seq:
                    self.dropcapture(existing)
                continue
            if state != state_waiting:
                continue
            token = self.newtoken()
            cap = capture(entry, token, seq)
            cap.flags = struct.unpack_from("<Q", raw, slot_flags)[0]
            cap.packetid = struct.unpack_from("<Q", raw, slot_packetid)[0]
            cap.length = struct.unpack_from("<Q", raw, slot_length)[0]
            for name in slot_reg_names:
                offset = slot_reg_offsets[name] - slot_snapshot
                cap.regs[name] = struct.unpack_from("<Q", raw, slot_snapshot + offset)[0]
            entry.capture = cap
            if entry.callback is not None:
                try:
                    result = entry.callback(cap)
                except Exception as problem:
                    entry.lasterror = type(problem).__name__ + ": " + str(problem)
                    result = {"blocked": False}
                if result == "defer" or (isinstance(result, dict) and result.get("defer")):
                    self.pending[token] = cap
                    continue
                if result is None:
                    self.respond(cap, {"blocked": False})
                else:
                    self.respond(cap, result)
                continue
            if entry.autopass and (time.monotonic() - self.lastpoll > self.lua_window):
                self.respond(cap, {"blocked": False})
                continue
            self.pending[token] = cap

    def scanfast(self, entry):
        slot = entry.slot
        raw = slot.read(0, slot_snapshot + 0x80)
        if len(raw) < slot_snapshot + 0x80:
            return
        magic = struct.unpack_from("<Q", raw, slot_magic)[0]
        if magic != slot_magic_value:
            return
        if struct.unpack_from("<Q", raw, slot_state)[0] != 0:
            return
        seq = struct.unpack_from("<Q", raw, slot_sequence)[0]
        if seq == entry.lastseq:
            return
        length = struct.unpack_from("<Q", raw, slot_length)[0]
        if length < 1 or length > slot_payload_size:
            entry.lastseq = seq
            return
        body = slot.read(slot_payload, int(length))
        if len(body) < length:
            return
        check = slot.read(0, slot_sequence + 8)
        if len(check) < slot_sequence + 8:
            return
        if struct.unpack_from("<Q", check, slot_state)[0] != 0:
            return
        if struct.unpack_from("<Q", check, slot_sequence)[0] != seq:
            return
        entry.lastseq = seq
        cap = capture(entry, self.newtoken(), seq)
        cap.flags = struct.unpack_from("<Q", raw, slot_flags)[0]
        cap.packetid = 0
        cap.length = length
        for name in slot_reg_names:
            offset = slot_reg_offsets[name] - slot_snapshot
            cap.regs[name] = struct.unpack_from("<Q", raw, slot_snapshot + offset)[0]
        cap.captured = body
        cap.delivered = True
        try:
            event = self.captureevent(cap)
        except Exception as problem:
            entry.lasterror = type(problem).__name__ + ": " + str(problem)
            event = None
        if event is None:
            return
        event["ephemeral"] = True
        self.events.append(event)
        while len(self.events) > self.eventsmax:
            self.events.popleft()

    def respond(self, cap, result):
        slot = cap.slot
        raw = slot.read(0, slot_sequence + 8)
        if len(raw) < slot_sequence + 8:
            self.dropcapture(cap)
            return False
        state = struct.unpack_from("<Q", raw, slot_state)[0]
        seq = struct.unpack_from("<Q", raw, slot_sequence)[0]
        if state != state_waiting or seq != cap.slotseq:
            self.dropcapture(cap)
            return False
        if result is None:
            result = {"blocked": False}
        if isinstance(result, bool):
            result = {"blocked": result}
        elif isinstance(result, int):
            result = {"decision": result}
        if not isinstance(result, dict):
            result = {"blocked": False}
        decision = result.get("decision")
        blocked = bool(result.get("blocked", False))
        decisionval = 0
        if decision is None:
            decisionval = 1 if blocked else 0
        else:
            decisionval = 1 if int(decision) else 0
        ok = slot.respond(
            cap.slotseq,
            blocked=bool(decisionval),
            retval=result.get("retval", getattr(cap.entry, "blockretval", 0)),
            regs=result.get("regs"),
            packetid=result.get("packetid", result.get("id")),
            length=result.get("length"),
            payload=result.get("payload", result.get("data")),
            decision=decisionval,
        )
        self.dropcapture(cap)
        return ok

    def captureevent(self, cap):
        entry = cap.entry
        result = {}
        if entry.decoder is not None:
            decoded = entry.decoder(cap)
            if decoded is None:
                return None
            if isinstance(decoded, (bytes, bytearray, memoryview)):
                result = {"data": bytes(decoded)}
            elif isinstance(decoded, dict):
                result = dict(decoded)
            else:
                return None
        direction = result.get("direction", entry.direction)
        if direction not in ("send", "receive"):
            direction = "send"
        if "data" in result:
            rawdata = result["data"]
            if rawdata is None:
                rawdata = b""
            if isinstance(rawdata, str):
                rawdata = rawdata.encode("utf-8", "replace")
            else:
                rawdata = bytes(rawdata)
        else:
            rawdata = cap.payload()
        packetid = result.get("id", result.get("packetid", cap.packetid))
        if packetid is None:
            packetid = 0
        event = {
            "token": cap.token,
            "direction": direction,
            "id": int(packetid or 0),
            "data": rawdata,
            "size": len(rawdata),
            "priority": int(result.get("priority", 0) or 0),
            "reliability": int(result.get("reliability", 0) or 0),
        }
        if result.get("skip"):
            event["skip"] = True
        return event

    def readycaptures(self):
        ready = []
        for token, cap in list(self.pending.items()):
            if cap.delivered:
                continue
            raw = cap.slot.read(0, slot_sequence + 8)
            if len(raw) < slot_sequence + 8:
                self.dropcapture(cap)
                continue
            state = struct.unpack_from("<Q", raw, slot_state)[0]
            seq = struct.unpack_from("<Q", raw, slot_sequence)[0]
            if state != state_waiting or seq != cap.slotseq:
                self.dropcapture(cap)
                continue
            ready.append(cap)
        return ready

    def drainall(self):
        events = []
        while self.events:
            events.append(self.events.popleft())
        for cap in self.readycaptures():
            try:
                event = self.captureevent(cap)
            except Exception as problem:
                cap.entry.lasterror = type(problem).__name__ + ": " + str(problem)
                event = None
            if event is None:
                self.respond(cap, {"blocked": False})
                continue
            cap.delivered = True
            events.append(event)
        return events

    def pendinglist(self):
        with self.lock:
            self.lastpoll = time.monotonic()
            self.scan()
            return self.drainall()

    def pollbody(self, body=None):
        with self.lock:
            self.lastpoll = time.monotonic()
            self.scan()
            events = self.drainall()
        items = []
        for event in events:
            rawdata = event.get("data") or b""
            item = {
                "direction": event["direction"],
                "id": event["id"],
                "data": base64.b64encode(bytes(rawdata)).decode("ascii"),
                "size": len(rawdata),
                "priority": event.get("priority", 0),
                "reliability": event.get("reliability", 0),
            }
            if not event.get("ephemeral"):
                item["token"] = event["token"]
            if event.get("skip"):
                item["skip"] = True
            items.append(item)
        connected = bool(self.mem is not None and self.mem.valid())
        if connected:
            base = getattr(self.mem, "base", 0) or 0
            if base:
                connected = bool(self.mem.readbytes(base, 2))
        return json.dumps({"connected": connected, "events": items})

    def decidebody(self, body=None):
        if not isinstance(body, dict):
            body = {}
        decisions = body.get("decisions") or []
        answered = 0
        with self.lock:
            for item in decisions:
                if not isinstance(item, dict):
                    continue
                token = item.get("token")
                cap = self.pending.get(token)
                if cap is None:
                    continue
                result = {"blocked": bool(item.get("blocked", False))}
                for key in ("retval", "regs", "packetid", "length", "payload", "data", "decision"):
                    if key in item:
                        result[key] = item[key]
                if self.respond(cap, result):
                    answered += 1
        return json.dumps({"ok": True, "answered": answered})

    def stop(self):
        self.running = False
        thread = self.thread
        self.thread = None
        if thread is not None and thread is not threading.current_thread():
            try:
                thread.join(timeout=1.0)
            except Exception:
                pass


service = hookservice()
activehooks = []
packetconfig = {
    "mem": None,
    "sendtarget": 0,
    "recvtarget": 0,
    "sendargs": (),
    "recvargs": (),
    "sendargindex": None,
    "recvargindex": None,
}


def startservice(mem=None, interval=None, lua_window=None):
    with service.lock:
        if mem is not None:
            service.attach(mem)
        if interval is not None:
            service.interval = max(0.0005, float(interval))
        if lua_window is not None:
            service.lua_window = max(0.01, float(lua_window))
        service.ensure()
    return service


def stopservice():
    service.stop()


installlock = threading.RLock()
hookregistry = {}
raknetbsvtable = "BitStreamVtable"
raknetinstalltargets = (
    ("TransportSend", "send", "bs", "rdx", True),
    ("ConnectionSend", "send", "bs", "rdx", True),
    ("PeerSend", "send", "bs", "rsi", False),
    ("ClientReceive", "receive", "packet", "rsi", False),
)


def sendhookdecoder(cap):
    raw = cap.payload()
    if not raw:
        return None
    return {"direction": "send", "id": raw[0], "data": raw, "priority": 0, "reliability": 0}


def receivehookdecoder(cap):
    raw = cap.payload()
    if not raw:
        return None
    return {"direction": "receive", "id": raw[0], "data": raw, "priority": 0, "reliability": 0}


def rvafor(offs, name, default=0):
    value = 0
    if offs is not None:
        getter = getattr(offs, "get", None)
        if callable(getter):
            try:
                value = int(getter("RakNet." + name, 0) or 0)
            except Exception:
                value = 0
        elif isinstance(offs, dict):
            group = offs.get("RakNet") or {}
            if isinstance(group, dict):
                try:
                    value = int(group.get(name, 0) or 0)
                except Exception:
                    value = 0
    if not value:
        try:
            from ..update.offsets import Offsets
            value = int(getattr(Offsets.RakNet, name, 0) or 0)
        except Exception:
            value = 0
    if not value and default:
        value = int(default)
    return value


def prunehooks(mem):
    pid = int(getattr(mem, "pid", 0) or 0)
    base = int(getattr(mem, "base", 0) or 0)
    with service.lock:
        for key in list(hookregistry.keys()):
            handle = hookregistry.get(key)
            if key[0] == pid and key[1] == base:
                continue
            hookregistry.pop(key, None)
            if handle is None:
                continue
            handle.active = False
            if handle in activehooks:
                activehooks.remove(handle)
            entry = getattr(handle, "entry", None)
            if entry is not None:
                entry.active = False
                if service.entries.get(entry.slot.address) is entry:
                    service.entries.pop(entry.slot.address, None)


def installtarget(mem, target, direction, layout, srcreg, vtableaddr=0, decoder=None):
    key = (int(getattr(mem, "pid", 0) or 0), int(getattr(mem, "base", 0) or 0), int(target))
    existing = hookregistry.get(key)
    if existing is not None and existing.active:
        current = b""
        try:
            current = mem.readbytes(int(target), 6)
        except Exception:
            current = b""
        if current and current == jmp14(existing.handler)[:6]:
            existing.mem = mem
            if existing.slot is not None:
                existing.slot.mem = mem
            entry = getattr(existing, "entry", None)
            if entry is not None:
                entry.mem = mem
                with service.lock:
                    service.entries[entry.slot.address] = entry
                    service.ensure()
            return existing
        try:
            existing.mem = mem
            removehook(existing)
        except Exception:
            pass
        hookregistry.pop(key, None)
    elif existing is not None:
        hookregistry.pop(key, None)
    chosen = decoder
    if chosen is None:
        chosen = sendhookdecoder if direction == "send" else receivehookdecoder
    handle = hookfunction(mem, target, callback=None, direction=direction,
                          decoder=chosen, fast=True, layout=layout,
                          srcreg=srcreg, vtableaddr=vtableaddr)
    if handle is None:
        return None
    hookregistry[key] = handle
    return handle


netcache = {}
vthijacks = {}
vthijackerror = ""


class vtpatch:
    def __init__(self):
        self.kind = "patch"
        self.mem = None
        self.slot = None
        self.entry = None
        self.direction = "send"
        self.slotoffset = 0
        self.stubaddr = 0
        self.codeblock = None
        self.active = True


class vtobject:
    def __init__(self):
        self.mem = None
        self.obj = 0
        self.vtableaddr = 0
        self.origvptr = 0
        self.fakeaddr = 0
        self.pageblock = None
        self.patches = {}
        self.active = True
        self.key = None


def canonicalptr(value):
    try:
        number = int(value)
    except Exception:
        return False
    return 0x10000 <= number < canonicalcap


def scanvptr(mem, value, minimum=0x1000000):
    pid = int(getattr(mem, "pid", 0) or 0)
    if not pid or not value:
        return 0
    pattern = struct.pack("<Q", int(value) & mask64)
    regions = []
    for start, end, perm, offset, path in mapsfor(pid):
        if "r" in perm and "w" in perm and end > start:
            regions.append((end - start, start, end))
    regions.sort(reverse=True)
    for size, start, end in regions:
        if size < minimum:
            break
        pos = start
        while pos < end:
            chunk = mem.readbytes(pos, min(0x1000000, end - pos))
            if not chunk:
                break
            index = chunk.find(pattern)
            if index >= 0:
                return pos + index
            pos += len(chunk)
    return 0


def recoverstale(mem, vtableaddr):
    pid = int(getattr(mem, "pid", 0) or 0)
    if not pid or not vtableaddr:
        return 0
    needle = struct.pack("<Q", int(vtpage_magic))
    hits = []
    for start, end, perm, offset, path in mapsfor(pid):
        if "r" not in perm or "w" not in perm or path:
            continue
        if end <= start:
            continue
        pos = start
        while pos < end:
            chunk = mem.readbytes(pos, min(0x1000000, end - pos))
            if not chunk:
                break
            index = chunk.find(needle)
            while index >= 0:
                hits.append(pos + index)
                index = chunk.find(needle, index + 1)
            pos += len(chunk)
    for marker in hits:
        try:
            raw = mem.readbytes(marker, 24)
        except Exception:
            continue
        if len(raw) < 24:
            continue
        magic, origvptr, stored = struct.unpack("<QQQ", raw)
        if magic != vtpage_magic or stored != int(vtableaddr) or not canonicalptr(origvptr):
            continue
        fakeaddr = marker - 0xBF0
        obj = scanvptr(mem, fakeaddr)
        if not obj:
            continue
        try:
            if mem.writebytes(obj, struct.pack("<Q", origvptr)) and mem.readptr(obj) == origvptr:
                return obj
        except Exception:
            continue
    return 0


def resolvenet(mem, offs=None):
    if mem is None or not mem.valid():
        return {}
    pid = int(getattr(mem, "pid", 0) or 0)
    base = int(getattr(mem, "base", 0) or 0)
    if not pid or not base:
        return {}
    key = (pid, base)
    cache = netcache.get(key) or {}
    clientvptr = base + rvafor(offs, "ClientVtable", 0x73126F8)
    repvptr = base + rvafor(offs, "ReplicatorVtable", 0x7311588)
    connvptr = base + rvafor(offs, "TransportVtable", 0x71251C0)
    client = cache.get("client", 0)
    if not client or not vptrvalid(mem, client, clientvptr):
        client = scanvptr(mem, clientvptr)
    replicator = cache.get("replicator", 0)
    if client:
        if not replicator or not vptrvalid(mem, replicator, repvptr):
            replicator = 0
            for field in (rvafor(offs, "ClientReplicator", 0xEE8),
                          rvafor(offs, "ClientReplicatorAlt", 0xEF0)):
                if not field:
                    continue
                address = mem.readptr(client + field)
                if address and vptrvalid(mem, address, repvptr):
                    replicator = address
                    break
        if not replicator:
            replicator = scanvptr(mem, repvptr)
    else:
        replicator = 0
    connection = cache.get("connection", 0)
    if not connection or not vptrvalid(mem, connection, connvptr):
        connection = 0
        if replicator:
            field = rvafor(offs, "ReplicatorConnection", 0x108)
            if field:
                address = mem.readptr(replicator + field)
                if address and vptrvalid(mem, address, connvptr):
                    connection = address
        if not connection:
            connection = scanvptr(mem, connvptr)
        if not connection:
            connection = recoverstale(mem, connvptr)
    result = {"client": client, "replicator": replicator, "connection": connection}
    netcache[key] = result
    return result


def sendstubfactory(mem, offs, base):
    vtable = rvafor(offs, "NetworkStreamVtable", 0x6F0AC08)
    vtableaddr = base + vtable if vtable else 0

    def build(slotaddr, trampolineaddr):
        return fastcapturestub(int(slotaddr), layout="netstream", srcreg="rdx",
                               vtableaddr=vtableaddr, maxsize=slot_payload_size,
                               trampolineaddr=int(trampolineaddr))

    return build


def recvstubfactory(mem, offs, base):
    def build(slotaddr, trampolineaddr):
        return fastcapturestub(int(slotaddr), layout="recvdrain", srcreg="rdi",
                               maxsize=slot_payload_size,
                               trampolineaddr=int(trampolineaddr))

    return build


def messagestubfactory(mem, offs, base):
    def build(slotaddr, trampolineaddr):
        return fastcapturestub(int(slotaddr), layout="message", srcreg="rsi",
                               maxsize=slot_payload_size,
                               trampolineaddr=int(trampolineaddr))

    return build


def ensurevtpatch(patch):
    if patch is None or patch.entry is None:
        return
    patch.entry.mem = patch.mem
    patch.entry.slot = patch.slot
    patch.entry.active = True
    with service.lock:
        service.entries[patch.slot.address] = patch.entry
        service.ensure()


def freevtpatch(patch, allowfree=True):
    try:
        if patch.entry is not None:
            service.unregister(patch)
    except Exception:
        pass
    if patch.entry is not None:
        patch.entry.active = False
        try:
            with service.lock:
                slot = getattr(patch.entry, "slot", None)
                if slot is not None and service.entries.get(slot.address) is patch.entry:
                    service.entries.pop(slot.address, None)
        except Exception:
            pass
    release = allowfree and patch.mem is not None and patch.mem.valid()
    if release:
        if patch.codeblock is not None:
            try:
                patch.codeblock.free()
            except Exception:
                pass
        if patch.slot is not None and getattr(patch.slot, "block", None) is not None:
            try:
                patch.slot.block.free()
            except Exception:
                pass
    patch.codeblock = None
    patch.slot = None
    patch.entry = None
    patch.active = False


def restorevtobject(record, allowfree=True):
    if record is None:
        return False
    mem = record.mem
    restored = False
    alive = mem is not None and mem.valid()
    if alive:
        try:
            if canonicalptr(record.obj) and mem.readptr(record.obj) == record.fakeaddr:
                if mem.writebytes(record.obj, struct.pack("<Q", record.origvptr)):
                    restored = True
        except Exception:
            restored = False
    for patch in list(record.patches.values()):
        freevtpatch(patch, allowfree and alive)
    record.patches.clear()
    if record.pageblock is not None and allowfree and alive:
        try:
            record.pageblock.free()
        except Exception:
            pass
    record.pageblock = None
    record.active = False
    return restored


def prunevthijacks(mem):
    pid = int(getattr(mem, "pid", 0) or 0)
    base = int(getattr(mem, "base", 0) or 0)
    for key in list(vthijacks.keys()):
        record = vthijacks.pop(key, None)
        if key[0] == pid and key[1] == base:
            if record is not None:
                vthijacks[key] = record
            continue
        if record is None:
            continue
        for patch in list(record.patches.values()):
            freevtpatch(patch, False)
        record.patches.clear()
        record.pageblock = None
        record.active = False


def stopvthijacks():
    for key in list(vthijacks.keys()):
        record = vthijacks.pop(key, None)
        restorevtobject(record, True)


def addvtpatch(record, spec):
    global vthijackerror
    slotoffset = int(spec[0]) & ~7
    direction = spec[1]
    factory = spec[2]
    decoder = spec[3]
    existing = record.patches.get(slotoffset)
    if existing is not None and existing.active:
        ensurevtpatch(existing)
        return True
    if existing is not None:
        record.patches.pop(slotoffset, None)
    mem = record.mem
    try:
        origslot = mem.readptr(int(record.vtableaddr) + slotoffset)
    except Exception:
        origslot = 0
    if not canonicalptr(origslot):
        vthijackerror = "the vtable slot is empty"
        return False
    codeblock = alloccode(mem, pagesize)
    if codeblock is None:
        vthijackerror = "could not allocate the hook stub"
        return False
    slot = allocslot(mem, target=origslot)
    if slot is None:
        codeblock.free()
        vthijackerror = "could not allocate the hook slot"
        return False
    stub = factory(int(slot), int(origslot))
    if not stub or len(stub) > pagesize:
        slot.block.free()
        codeblock.free()
        vthijackerror = "the hook stub does not fit"
        return False
    if not codeblock.write(stub, 0) or codeblock.read(0, len(stub)) != stub:
        slot.block.free()
        codeblock.free()
        vthijackerror = "could not write the hook stub"
        return False
    entrybytes = struct.pack("<Q", int(codeblock))
    if not record.pageblock.write(entrybytes, 0x10 + slotoffset):
        slot.block.free()
        codeblock.free()
        vthijackerror = "could not patch the fake vtable"
        return False
    if record.pageblock.read(0x10 + slotoffset, 8) != entrybytes:
        slot.block.free()
        codeblock.free()
        vthijackerror = "the fake vtable readback failed"
        return False
    patch = vtpatch()
    patch.mem = mem
    patch.slot = slot
    patch.direction = direction
    patch.slotoffset = slotoffset
    patch.stubaddr = int(codeblock)
    patch.codeblock = codeblock
    patch.active = True
    try:
        patch.entry = service.register(patch, callback=None, direction=direction, decoder=decoder, autopass=True, blockretval=0, fast=True)
    except Exception as problem:
        slot.block.free()
        codeblock.free()
        vthijackerror = type(problem).__name__ + ": " + str(problem)
        return False
    record.patches[slotoffset] = patch
    return True


def anonymouswrite(pid, address):
    try:
        for start, end, perm, offset, path in mapsfor(pid):
            if start <= address < end:
                return "w" in perm and not path
    except Exception:
        return False
    return False


def adoptioncheck(mem, obj, vtableaddr, current):
    if not canonicalptr(current):
        return 0
    try:
        raw = mem.readbytes(int(current) - 0x10 + 0xC00, 24)
    except Exception:
        raw = b""
    if len(raw) >= 24:
        magic, origvptr, stored = struct.unpack("<QQQ", raw)
        if magic == vtpage_magic and stored == int(vtableaddr) and canonicalptr(origvptr):
            return int(origvptr)
    pid = int(getattr(mem, "pid", 0) or 0)
    if pid and anonymouswrite(pid, int(current)):
        try:
            originalinfo = mem.readptr(int(vtableaddr) - 8)
            currentinfo = mem.readptr(int(current) - 8)
        except Exception:
            originalinfo = 0
            currentinfo = 0
        if originalinfo and originalinfo == currentinfo:
            return int(vtableaddr)
    return 0


def vptrvalid(mem, address, expected):
    if not address:
        return False
    try:
        current = mem.readptr(address)
    except Exception:
        return False
    if current == int(expected):
        return True
    return bool(adoptioncheck(mem, address, expected, current))


def installvtobject(mem, obj, vtableaddr, specs):
    global vthijackerror
    pid = int(getattr(mem, "pid", 0) or 0)
    base = int(getattr(mem, "base", 0) or 0)
    if not pid or not base or not obj or not vtableaddr:
        return None
    key = (pid, base, int(obj))
    existing = vthijacks.get(key)
    if existing is not None and existing.active:
        try:
            current = mem.readptr(obj)
        except Exception:
            current = 0
        if current == existing.fakeaddr:
            for spec in specs:
                if not addvtpatch(existing, spec):
                    return None
            return existing
        if current == existing.origvptr:
            if mem.writebytes(obj, struct.pack("<Q", existing.fakeaddr)) and mem.readptr(obj) == existing.fakeaddr:
                for spec in specs:
                    if not addvtpatch(existing, spec):
                        return None
                return existing
        restorevtobject(existing, True)
        vthijacks.pop(key, None)
    elif existing is not None:
        vthijacks.pop(key, None)
    try:
        origvptr = mem.readptr(obj)
    except Exception:
        origvptr = 0
    if origvptr != int(vtableaddr):
        restored = adoptioncheck(mem, obj, vtableaddr, origvptr)
        if restored:
            pagebase = int(origvptr) - 0x10
            if mem.writebytes(obj, struct.pack("<Q", restored)) and mem.readptr(obj) == restored:
                try:
                    oldblock = remoteblock(pagebase, pagesize, mem, True)
                    oldblock.free()
                except Exception:
                    pass
                origvptr = restored
        if origvptr != int(vtableaddr):
            vthijackerror = "unexpected vptr at %#x" % int(obj)
            return None
    highest = 0
    for spec in specs:
        slotoffset = int(spec[0]) & ~7
        if slotoffset < 0 or slotoffset >= 0x800:
            vthijackerror = "invalid vtable slot offset"
            return None
        if slotoffset > highest:
            highest = slotoffset
    span = 0x10 + max(highest + 0x40, 0x800)
    try:
        raw = mem.readbytes(int(vtableaddr) - 0x10, span)
    except Exception:
        raw = b""
    if len(raw) < span:
        vthijackerror = "the vtable is unreadable"
        return None
    pageblock = allocdata(mem, pagesize)
    if pageblock is None:
        vthijackerror = "could not allocate the fake vtable"
        return None
    record = vtobject()
    record.mem = mem
    record.obj = int(obj)
    record.vtableaddr = int(vtableaddr)
    record.origvptr = int(origvptr)
    record.fakeaddr = int(pageblock) + 0x10
    record.pageblock = pageblock
    record.key = key
    record.active = True
    if not pageblock.write(bytes(raw), 0):
        pageblock.free()
        vthijackerror = "could not write the fake vtable"
        return None
    marker = struct.pack("<QQQ", vtpage_magic, int(origvptr), int(vtableaddr))
    pageblock.write(marker, 0xC00)
    for spec in specs:
        if not addvtpatch(record, spec):
            restorevtobject(record, True)
            return None
    if not mem.writebytes(obj, struct.pack("<Q", record.fakeaddr)):
        restorevtobject(record, True)
        vthijackerror = "could not patch the object vptr"
        return None
    if mem.readptr(obj) != record.fakeaddr:
        mem.writebytes(obj, struct.pack("<Q", record.origvptr))
        restorevtobject(record, True)
        vthijackerror = "the object vptr patch did not stick"
        return None
    vthijacks[key] = record
    return record


def refresh(mem=None, root=None, offs=None):
    global vthijackerror
    if mem is None:
        mem = service.mem or packetconfig.get("mem")
    if mem is None or not mem.valid():
        return 0
    with installlock:
        vthijackerror = ""
        prunevthijacks(mem)
        base = int(getattr(mem, "base", 0) or 0)
        if not base:
            return 0
        objects = resolvenet(mem, offs)
        installed = 0
        conn = int(objects.get("connection", 0) or 0)
        connvptr = base + rvafor(offs, "TransportVtable", 0x71251C0)
        if conn and vptrvalid(mem, conn, connvptr):
            specs = []
            sendslot = rvafor(offs, "SendVtableSlot", 7) * 8
            specs.append((sendslot, "send", sendstubfactory(mem, offs, base), sendhookdecoder))
            if packetconfig.get("receivemode", "connection") == "connection":
                recvslot = rvafor(offs, "ConnectionReceiveSlot", 0xB8)
                specs.append((recvslot, "receive", recvstubfactory(mem, offs, base), receivehookdecoder))
            record = installvtobject(mem, conn, connvptr, specs)
            if record is not None:
                installed += len(record.patches)
        replicator = int(objects.get("replicator", 0) or 0)
        repvptr = base + rvafor(offs, "ReplicatorVtable", 0x7311588)
        if (packetconfig.get("receivemode", "connection") == "replicator"
                and replicator and vptrvalid(mem, replicator, repvptr)):
            slotoffset = rvafor(offs, "ReplicatorReceiveSlot", 0x2C0)
            record = installvtobject(mem, replicator, repvptr,
                                     [(slotoffset, "receive", messagestubfactory(mem, offs, base), receivehookdecoder)])
            if record is not None:
                installed += len(record.patches)
        service.raknetinstalled = installed
        if vthijackerror:
            service.lastscanerror = vthijackerror
        return installed


def start(mem=None, root=None, offs=None):
    if mem is None or not mem.valid():
        return False
    with service.lock:
        service.attach(mem)
        packetconfig["mem"] = mem
        service.lastpoll = time.monotonic()
        service.ensure()
    installed = refresh(mem, root, offs)
    with installlock:
        prunehooks(mem)
        base = int(getattr(mem, "base", 0) or 0)
        if not base:
            return True
        fallback = 0
        if not installed:
            missing = 0
            for name, direction, layout, srcreg, checkvtable in raknetinstalltargets:
                rva = rvafor(offs, name, 0)
                if not rva:
                    missing += 1
                    continue
                vtableaddr = 0
                if layout == "bs" and checkvtable:
                    vtable = rvafor(offs, raknetbsvtable, 0)
                    if vtable:
                        vtableaddr = base + vtable
                handle = installtarget(mem, base + rva, direction, layout, srcreg,
                                       vtableaddr=vtableaddr)
                if handle is not None:
                    fallback += 1
        service.raknetinstalled = int(installed) + int(fallback)
        service.lastscanerror = vthijackerror
    return True


def install(mem=None, root=None, offs=None):
    return start(mem, root, offs)


def pending():
    return service.pendinglist()


def drain():
    return service.pendinglist()


def decide(token, blocked=False):
    with service.lock:
        cap = service.pending.get(token)
        if cap is None:
            try:
                cap = service.pending.get(int(token))
            except Exception:
                cap = None
        if cap is None:
            return False
        return service.respond(cap, {"blocked": bool(blocked)})


def stop():
    with installlock:
        stopvthijacks()
        hookregistry.clear()
        handles = list(activehooks)
        for handle in handles:
            try:
                if handle is not None and handle.active:
                    removehook(handle)
            except Exception:
                pass
        activehooks.clear()
    service.stop()
    with service.lock:
        service.entries.clear()
        service.pending.clear()
        service.events.clear()
        service.raknetinstalled = 0
    return True


def sendpacket(data=b""):
    mem = packetconfig.get("mem") or service.mem
    target = int(packetconfig.get("sendtarget") or 0)
    if mem is None or not mem.valid():
        return False
    if isinstance(data, str):
        data = data.encode("utf-8", "replace")
    try:
        payload = bytes(data)
    except Exception:
        return False
    if not target:
        packetconfig["sends"] = int(packetconfig.get("sends", 0) or 0) + 1
        packetconfig["lastsendsize"] = len(payload)
        return True
    ok, value = injectsend(mem, target, payload,
                           args=packetconfig.get("sendargs") or (),
                           argindex=packetconfig.get("sendargindex"))
    return bool(ok)


def receivepacket(data=b""):
    return injectreceive(data)


def rakpoll(body=None):
    return service.pollbody(body)


def rakdecide(body=None):
    return service.decidebody(body)


def raksync(body=None):
    return service.pollbody(body)


def qpoll(body=None):
    return service.pollbody(body)


def qdecide(body=None):
    return service.decidebody(body)


def configurepackets(mem=None, sendtarget=0, recvtarget=0, sendargs=(),
                     recvargs=(), sendargindex=None, recvargindex=None):
    if mem is not None:
        packetconfig["mem"] = mem
        service.attach(mem)
    if sendtarget:
        packetconfig["sendtarget"] = int(sendtarget)
    if recvtarget:
        packetconfig["recvtarget"] = int(recvtarget)
    if sendargs is not None:
        packetconfig["sendargs"] = tuple(sendargs)
    if recvargs is not None:
        packetconfig["recvargs"] = tuple(recvargs)
    if sendargindex is not None:
        packetconfig["sendargindex"] = sendargindex
    if recvargindex is not None:
        packetconfig["recvargindex"] = recvargindex
    return packetconfig


def _packetpayload(body):
    if not isinstance(body, dict):
        return b""
    raw = body.get("data", "")
    if isinstance(raw, str):
        try:
            return base64.b64decode(raw)
        except Exception:
            return b""
    try:
        return bytes(raw)
    except Exception:
        return b""


def raksend(body=None):
    payload = _packetpayload(body)
    mem = packetconfig.get("mem") or service.mem
    target = int(packetconfig.get("sendtarget") or 0)
    if mem is None or not mem.valid() or not target:
        return json.dumps({"ok": False, "error": "the native send target is not configured"})
    ok, value = injectsend(mem, target, payload,
                           args=packetconfig.get("sendargs") or (),
                           argindex=packetconfig.get("sendargindex"))
    return json.dumps({"ok": bool(ok), "value": int(value) & mask64 if ok else 0,
                       "error": "" if ok else str(value)})


def rakrecv(body=None):
    payload = _packetpayload(body)
    mem = packetconfig.get("mem") or service.mem
    target = int(packetconfig.get("recvtarget") or 0)
    if mem is None or not mem.valid() or not target:
        return json.dumps({"ok": False, "error": "the native receive target is not configured"})
    ok, value = injectsend(mem, target, payload,
                           args=packetconfig.get("recvargs") or (),
                           argindex=packetconfig.get("recvargindex"))
    return json.dumps({"ok": bool(ok), "value": int(value) & mask64 if ok else 0,
                       "error": "" if ok else str(value)})


def rak_receive(body=None):
    return rakrecv(body)


def rakreceive(body=None):
    return rakrecv(body)
