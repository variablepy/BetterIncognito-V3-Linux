import hashlib
import os
import threading

from . import bytecode
from ..update.offsets import getoffsets

_offs = getoffsets()
containeroffset = _offs.get("ModuleScript.ByteCode", 0x110)
containerbuffer = _offs.get("ByteCode.Buffer", 0x28)
containerlength = _offs.get("ByteCode.Length", 0x20)
containercapacity = _offs.get("ByteCode.Capacity", 0x18)
containerdigest = _offs.get("ByteCode.Digest", 0x00)
digestsize = 16
containersize = _offs.get("ByteCode.Size", 0x50)
modulecachefield = _offs.get("ModuleScript.State", 0x128)
flagfield = _offs.get("ModuleScript.Flag", 0x120)
moduleotherfield = _offs.get("ModuleScript.Others")
cachefields = (0x130, 0x138, 0x140)
padbytes = 16
holderpath = ("CoreGui", "bihost")
slotnames = ("slot", "slot2", "slot3", "slot4")
slotbuffersize = 65536
slotcache = {}
slotlock = threading.Lock()
slotcounter = 0

def capacityfor(length):
    return ((length + 8) & ~7) | 1

def cleanup(mem):
    return

def installnode(mem, node, blob):
    global slotcounter
    if not mem or not mem.valid():
        return (False, "roblox is not attached")
    if not node or not getattr(node, "addr", 0):
        return (False, "the module is missing")
    if not blob:
        return (False, "the payload is empty")

    key = (getattr(mem, "pid", 0), node.addr)
    with slotlock:
        entry = slotcache.get(key)
        if entry is None:
            container = mem.alloc(containersize)
            if not container:
                return (False, "container allocation failed")
            needed = max(slotbuffersize, len(blob) + padbytes)
            buffer = mem.alloc(needed)
            if not buffer:
                return (False, "payload allocation failed")
            slotcounter += 1
            entry = {
                "container": container,
                "buffer": buffer,
                "buffersize": needed,
                "id": 0x8000 + slotcounter,
            }
            slotcache[key] = entry
        container = entry["container"]
        buffer = entry["buffer"]
        if len(blob) + padbytes > entry["buffersize"]:
            needed = max(slotbuffersize, len(blob) + padbytes)
            buffer = mem.alloc(needed)
            if not buffer:
                return (False, "payload allocation failed")
            entry["buffer"] = buffer
            entry["buffersize"] = needed

        if not mem.writebytes(buffer, blob + b"\x00" * padbytes):
            return (False, "payload write failed")
        if mem.readbytes(buffer, len(blob)) != blob:
            return (False, "payload readback mismatch")

        digest = hashlib.blake2b(blob + os.urandom(16), digest_size=digestsize).digest()
        writes = [
            (container + containerdigest, digest),
            (container + 0x10, b"\x00" * 8),
            (container + containercapacity, capacityfor(len(blob)).to_bytes(8, "little")),
            (container + containerlength, len(blob).to_bytes(8, "little")),
            (container + containerbuffer, buffer.to_bytes(8, "little")),
            (container + 0x30, entry["id"].to_bytes(8, "little")),
            (container + 0x38, (0x100000001).to_bytes(8, "little")),
            (container + 0x40, b"\x00" * 8),
            (container + 0x48, (0x7500000000000000).to_bytes(8, "little")),
        ]
        for address, data in writes:
            if not mem.writebytes(address, data):
                return (False, "container write failed at " + hex(address))

        if not mem.writeptr(node.addr + containeroffset, container):
            return (False, "container pointer write failed")

        cacheend = moduleotherfield if moduleotherfield and moduleotherfield > modulecachefield else modulecachefield + 0x28
        cachelength = cacheend - modulecachefield
        if cachelength <= 0 or cachelength > 0x100:
            cachelength = 0x28
        if not mem.writebytes(node.addr + modulecachefield, b"\x00" * cachelength):
            return (False, "cache reset failed")

        flagword = mem.readptr(node.addr + flagfield)
        if not mem.writeptr(node.addr + flagfield, flagword | 1):
            return (False, "flag reset failed")

        for fieldoffset in cachefields:
            if not mem.writeptr(node.addr + fieldoffset, 0):
                return (False, "cache wipe failed")

    return (True, {
        "ok": True,
        "reason": "",
        "container": container,
        "buffer": buffer,
        "size": len(blob),
        "digest": digest.hex(),
        "chunkname": "",
        "slot": node.name() or "",
    })

class pool:
    def __init__(self, mem, root):
        self.mem = mem
        self.root = root
        self.holder = None
        self.cursor = 0

    def locate(self):
        holder = self.root
        for name in holderpath:
            if not holder or not holder.addr:
                return False
            holder = holder.findchild(name)
            if not holder or not holder.addr:
                return False
        self.holder = holder
        return True

    def allslots(self):
        if not self.locate():
            return []
        found = []
        for name in slotnames:
            slot = self.holder.findchild(name)
            if slot and slot.addr:
                found.append(slot)
        return found

    def install(self, source, chunkname=""):
        slots = self.allslots()
        if not slots:
            return (False, "holder is not present in the datamodel")

        raw = bytecode.compilewrapped(source, 2, 1)
        if not raw:
            return (False, bytecode.formaterror(chunkname, ""))

        blob = bytecode.buildblob(raw)
        if not blob:
            return (False, "sign failed")

        slot = slots[self.cursor % len(slots)]
        self.cursor = (self.cursor + 1) % len(slots)

        ok, record = installnode(self.mem, slot, blob)
        if not ok:
            return (False, record)
        record["chunkname"] = chunkname
        return (True, record)
