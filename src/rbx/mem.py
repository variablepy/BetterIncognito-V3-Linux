import ctypes
import os
import threading

libc = ctypes.CDLL(None, use_errno=True)

class iovec(ctypes.Structure):
    _fields_ = [("base", ctypes.c_void_p), ("len", ctypes.c_size_t)]

libc.process_vm_readv.restype = ctypes.c_ssize_t
libc.process_vm_readv.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]
libc.process_vm_writev.restype = ctypes.c_ssize_t
libc.process_vm_writev.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]

stringcap = 8 * 1024 * 1024
chunksize = 16 * 1024 * 1024
mapexethreshold = 0x4000000
librobbloxmarker = b"\x7fELF"
arenaalign = 16

def readmemory(pid, address, size):
    if not pid or not address or size <= 0:
        return b""
    buf = ctypes.create_string_buffer(size)
    local = iovec(ctypes.cast(buf, ctypes.c_void_p), size)
    remote = iovec(ctypes.c_void_p(address), size)
    got = libc.process_vm_readv(pid, ctypes.byref(local), 1, ctypes.byref(remote), 1, 0)
    return buf.raw[:got] if got > 0 else b""

def writememory(pid, address, payload):
    if not pid or not address or not payload:
        return 0
    buf = ctypes.create_string_buffer(payload, len(payload))
    local = iovec(ctypes.cast(buf, ctypes.c_void_p), len(payload))
    remote = iovec(ctypes.c_void_p(address), len(payload))
    sent = libc.process_vm_writev(pid, ctypes.byref(local), 1, ctypes.byref(remote), 1, 0)
    return sent if sent > 0 else 0

def mapsfor(pid):
    try:
        lines = open(f"/proc/{pid}/maps", "r").read().splitlines()
    except OSError:
        return []
    out = []
    for line in lines:
        parts = line.split(maxsplit=5)
        if len(parts) < 5:
            continue
        bounds = parts[0].split("-")
        start = int(bounds[0], 16)
        end = int(bounds[1], 16)
        path = parts[5] if len(parts) > 5 else ""
        out.append((start, end, parts[1], int(parts[2], 16), path))
    return out

def locateprocess(name=""):
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        pid = int(entry)
        for start, end, perm, offset, path in mapsfor(pid):
            if "x" in perm and end - start > mapexethreshold and offset == 0 and path.startswith("/memfd:") and readmemory(pid, start, 4) == librobbloxmarker:
                return pid, start, end - start
    return 0, 0, 0

class externalarena:
    def __init__(self, base=0, size=0):
        self.segments = []
        self.lock = threading.Lock()
        if base and size > 0:
            self.addsegment(base, size)

    def addsegment(self, base, size, skip=0):
        if not base or size <= 0:
            return
        start = (base + skip + arenaalign - 1) & ~(arenaalign - 1)
        end = (base + size) & ~(arenaalign - 1)
        if end > start:
            self.segments.append([start, end, start])

    @property
    def base(self):
        return self.segments[0][0] if self.segments else 0

    @property
    def size(self):
        return sum(end - start for start, end, _ in self.segments)

    def alloc(self, size):
        if size <= 0:
            return 0
        with self.lock:
            for segment in self.segments:
                start, end, cursor = segment
                address = (cursor + arenaalign - 1) & ~(arenaalign - 1)
                finish = address + size
                if finish <= end:
                    segment[2] = (finish + arenaalign - 1) & ~(arenaalign - 1)
                    return address
            return 0

    def covers(self, address):
        return any(start <= address < end for start, end, _ in self.segments)

    def free(self, address):
        return self.covers(address)

class memory:
    def __init__(self):
        self.pid = 0
        self.handle = None
        self.base = 0
        self.size = 0
        self.error = ""
        self.fallback = None
        self.arenalock = threading.Lock()

    def valid(self):
        return self.handle is not None

    def findprocessid(self, name):
        pid, base, size = locateprocess(name)
        if pid:
            self.base = base
            self.size = size
        return pid

    def attach(self, name, writable=True):
        self.detach()
        pid, base, size = locateprocess(name)
        if not pid:
            self.error = "process not found"
            return False
        self.pid = pid
        self.base = base
        self.size = size
        self.handle = pid
        self.error = ""
        return True

    def detach(self):
        self.handle = None
        self.pid = 0
        self.base = 0
        self.size = 0

    def readbytes(self, address, size):
        if not self.handle or not address or size <= 0:
            return b""
        if size <= chunksize:
            return readmemory(self.pid, address, size)
        out = bytearray()
        offset = 0
        while offset < size:
            part = readmemory(self.pid, address + offset, min(chunksize, size - offset))
            if not part:
                break
            out.extend(part)
            offset += len(part)
        return bytes(out)

    def writebytes(self, address, data):
        if not self.handle or not address or not data:
            return False
        payload = bytes(data)
        sent = writememory(self.pid, address, payload)
        return sent == len(payload)

    def readptr(self, address):
        raw = self.readbytes(address, 8)
        if len(raw) < 8:
            return 0
        return int.from_bytes(raw, "little")

    def readint(self, address):
        raw = self.readbytes(address, 4)
        if len(raw) < 4:
            return 0
        return int.from_bytes(raw, "little", signed=True)

    def readuint8(self, address):
        raw = self.readbytes(address, 1)
        if len(raw) < 1:
            return 0
        return raw[0]

    def readstring(self, address):
        if not address:
            return ""
        raw = self.readbytes(address, 24)
        if len(raw) < 24:
            return ""
        if raw[0] & 1:
            size = int.from_bytes(raw[8:16], "little")
            pointer = int.from_bytes(raw[16:24], "little")
            if not size or size > stringcap or not pointer:
                return ""
            body = self.readbytes(pointer, size)
            if len(body) < size:
                return ""
            return body.decode("utf-8", "replace")
        length = raw[0] >> 1
        if not length or length > 23:
            return ""
        return raw[1:1 + length].decode("utf-8", "replace")

    def alloc(self, size, protection=0):
        if size <= 0 or not self.pid or self.fallback is None:
            return 0
        with self.arenalock:
            address = self.fallback.alloc(size)
        if address and not self.writebytes(address, b"\x00" * size):
            return 0
        return address

    def free(self, address):
        if not address or not self.pid or self.fallback is None:
            return False
        return self.fallback.covers(address)

    def writeptr(self, address, value):
        return self.writebytes(address, int(value).to_bytes(8, "little"))

    def writeint(self, address, value):
        return self.writebytes(address, int(value & 0xFFFFFFFF).to_bytes(4, "little"))

    def writeuint8(self, address, value):
        return self.writebytes(address, bytes([value & 0xFF]))
