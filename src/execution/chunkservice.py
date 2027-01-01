import ctypes
import json
import math
import struct
import threading
import time

from . import chunkpool
from ..rbx import luastate, nativecall
from ..rbx import instance as instance_module
from ..rbx.instance import instance
from ..update.offsets import getoffsets

try:
    from ..rbx.mem import libc as _vm_libc, iovec as _vm_iovec
except Exception:
    _vm_libc = None
    _vm_iovec = None

_MIN_PTR = 0x10000
_MAX_PTR = 0x7FFFFFFFFFFF


def _inline_name(raw):
    if len(raw) < 24:
        return None
    if raw[0] & 1:
        return None
    length = raw[0] >> 1
    if length > 23:
        return None
    return raw[1:1 + length].decode("utf-8", "replace")

blobmarker = bytes.fromhex("527a104a5b3209e0")
requestslot = "request"
seqslot = "seq"
ackslot = "ack"
indexslot = "index"
opslot = "op"
argslot = "arg"
resultslot = "result"
valuefield = 160

class service:
    def __init__(self, mem, root, offs, interval=0.02):
        self.mem = mem
        self.root = root
        self.offs = offs
        self.interval = interval
        self.running = False
        self.thread = None
        self.served = 0
        self.error = ""
        self.pool = chunkpool.pool(mem, root)
        self.lastsource = ""
        self.lastindex = 0
        self.handled = 0
        self.vault = None
        self.fscalls = 0
        self.descriptors = {}
        self.descriptorpid = 0

    def holder(self):
        node = self.root
        for name in chunkpool.holderpath:
            if not node or not node.addr:
                return None
            node = node.findchild(name)
            if not node or not node.addr:
                return None
        return node

    def child(self, name):
        holder = self.holder()
        if not holder:
            return None
        found = holder.findchild(name)
        if found and found.addr:
            return found
        return None

    def readstring(self, node):
        return self.mem.readstring(node.addr + self.offs.get("Misc.Value", 160)) or ""

    def readint(self, node):
        return self.mem.readint(node.addr + self.offs.get("Misc.Value", 160))

    def writeint(self, node, value):
        return self.mem.writeint(node.addr + self.offs.get("Misc.Value", 160), value)

    def writebytes(self, node, text):
        valuebase = node.addr + self.offs.get("Misc.Value", 160)
        payload = text.encode("utf-8")
        if len(payload) <= 22:
            block = bytes([len(payload) << 1]) + payload + b"\x00" * (23 - len(payload))
            return self.mem.writebytes(valuebase, block)
        buffer = self.mem.alloc(len(payload) + 1)
        if not buffer:
            return False
        if not self.mem.writebytes(buffer, payload + b"\x00"):
            self.mem.free(buffer)
            return False
        cap = (len(payload) + 1) | 1
        header = cap.to_bytes(8, "little") + len(payload).to_bytes(8, "little") + buffer.to_bytes(8, "little")
        return bool(self.mem.writebytes(valuebase, header))

    def step(self):
        request = self.child(requestslot)
        seq = self.child(seqslot)
        ack = self.child(ackslot)
        index = self.child(indexslot)
        if request is None or seq is None or ack is None or index is None:
            return False

        wanted = self.readint(seq)
        if not wanted or wanted == self.handled:
            return False

        ops = self.child(opslot)
        args = self.child(argslot)
        result = self.child(resultslot)

        operation = ""
        payloadtext = ""
        if ops is not None and args is not None and result is not None:
            operation = self.readstring(ops)
            if operation:
                payloadtext = self.readstring(args)

        source = ""
        if not operation:
            source = self.readstring(request)

        if not operation and not source:
            return False

        self.handled = wanted

        if operation:
            self.fscalls += 1
            try:
                payload = json.loads(payloadtext or "{}")
            except ValueError:
                payload = {}
            outcome, failed = self.runoperation(operation, payload)
            self.writebytes(result, ("!" if failed else "+") + outcome)
            self.writeint(index, 0)
            self.writeint(ack, wanted)
            return True

        self.lastsource = source
        ok, detail = self.pool.install(source)
        if not ok:
            self.error = str(detail)
            self.writeint(ack, -wanted)
            return True
        slots = self.pool.allslots()
        position = 0
        for step in range(len(slots)):
            if slots[step].name() == detail.get("slot", ""):
                position = step + 1
                break
        self.served += 1
        self.lastindex = position
        self.writeint(index, position)
        self.writeint(ack, wanted)
        return True

    def _decode_rsb1(self, data):
        if len(data) < 12:
            return data
        import compression.zstd as zstd

        magic = b"RSB1"
        h_roll = [((data[i] ^ magic[i]) - i * 41) & 0xFF for i in range(4)]
        if bytes(data[i] ^ ((h_roll[i & 3] + i * 41) & 0xFF) for i in range(8, 12)) == b"\x28\xb5\x2f\xfd":
            try:
                decoded = bytes(data[i] ^ ((h_roll[i & 3] + i * 41) & 0xFF) for i in range(len(data)))
                return zstd.decompress(decoded[8:])
            except Exception:
                pass

        key = [data[i] ^ magic[i] for i in range(4)]
        if bytes(data[i] ^ key[i & 3] for i in range(8, 12)) == b"\x28\xb5\x2f\xfd":
            try:
                decoded = bytes(data[i] ^ key[i & 3] for i in range(len(data)))
                return zstd.decompress(decoded[8:])
            except Exception:
                pass

        return data

    def scriptbytecode(self, payload):
        import base64

        if isinstance(payload, dict):
            name = payload.get("path", "")
            token = payload.get("token", "")
        else:
            name = payload
            token = ""

        node = None
        if isinstance(token, str) and token:
            host = self.root.findchild("CoreGui")
            host = host.findchild("bihost") if host else None
            holder = host.findchild(token) if host else None
            if holder and holder.addr and holder.classname() == "ObjectValue":
                offs = self.offs or getoffsets()
                target = self.mem.readptr(holder.addr + offs.get("ObjectValue.Value", 0xA0))
                if target and 0x10000 < target < 0x7FFFFFFFFFFF:
                    node = instance(self.mem, self.offs, target)
        elif isinstance(name, str) and name:
            node = self.root
            for piece in name.split("."):
                if piece == "game" and node is self.root:
                    continue
                if not node or not node.addr:
                    return ("", True)
                node = node.findchild(piece)
                if not node or not node.addr:
                    return ("", True)

        if not node or not node.addr:
            return ("", True)

        kind = node.classname()
        if kind not in ("LocalScript", "ModuleScript", "Script", "CoreScript"):
            return ("", True)

        offs = self.offs or getoffsets()
        offsets = [
            offs.get("LocalScript.ByteCode", 0x110),
            offs.get("LocalScript.AltByteCode", 0x120),
        ]
        buf_off = offs.get("ByteCode.Buffer", 0x28)
        len_off = offs.get("ByteCode.Length", 0x20)
        cap_off = offs.get("ByteCode.Capacity", 0x18)
        for offset in offsets:
            container = self.mem.readptr(node.addr + offset)
            if not container or not (0x10000 < container < 0x7FFFFFFFFFFF):
                continue
            buffer = self.mem.readptr(container + buf_off)
            length = self.mem.readptr(container + len_off)
            capacity = self.mem.readptr(container + cap_off)
            if not buffer or not length or length > 5000000:
                continue
            if capacity < length:
                continue
            data = self.mem.readbytes(buffer, length)
            if not data or len(data) != length:
                continue
            data = self._decode_rsb1(data)
            return (base64.b64encode(data).decode("ascii"), False)

        tried = set(offsets)
        for offset in range(0x40, 0x400, 8):
            if offset in tried:
                continue
            container = self.mem.readptr(node.addr + offset)
            if not container or not (0x10000 < container < 0x7FFFFFFFFFFF):
                continue
            buffer = self.mem.readptr(container + buf_off)
            length = self.mem.readptr(container + len_off)
            capacity = self.mem.readptr(container + cap_off)
            if not buffer or buffer < 0x10000 or length < 16 or length > 5000000:
                continue
            if capacity < length or capacity > 0x4000000:
                continue
            data = self.mem.readbytes(buffer, length)
            if not data or len(data) != length:
                continue
            data = self._decode_rsb1(data)
            if data[:8] == blobmarker or data[:2] == b"\x0e\x03":
                return (base64.b64encode(data).decode("ascii"), False)

        return ("", True)

    def _batch_read(self, requests):
        if not requests:
            return []
        out = [b""] * len(requests)
        valid_indices = []
        for position, item in enumerate(requests):
            address, size = item
            if size > 0 and _MIN_PTR <= address <= _MAX_PTR:
                valid_indices.append(position)
        if not valid_indices:
            return out
        mem = self.mem
        pid = getattr(mem, "pid", 0) or 0
        usable = bool(pid and _vm_libc is not None and _vm_iovec is not None)
        if usable:
            try:
                if hasattr(mem, "valid") and not mem.valid():
                    usable = False
            except Exception:
                usable = False
        if not usable:
            for position in valid_indices:
                address, size = requests[position]
                try:
                    out[position] = mem.readbytes(address, size) or b""
                except Exception:
                    out[position] = b""
            return out
        cursor = 0
        while cursor < len(valid_indices):
            chunk = valid_indices[cursor:cursor + 900]
            cursor += len(chunk)
            total = 0
            for position in chunk:
                total += requests[position][1]
            try:
                local = (ctypes.c_char * total)()
                localvec = _vm_iovec(ctypes.cast(local, ctypes.c_void_p), total)
                remote = (_vm_iovec * len(chunk))(*[
                    _vm_iovec(ctypes.c_void_p(requests[position][0]), requests[position][1])
                    for position in chunk
                ])
                got = _vm_libc.process_vm_readv(
                    pid,
                    ctypes.byref(localvec),
                    1,
                    ctypes.byref(remote),
                    len(chunk),
                    0,
                )
            except Exception:
                got = -1
            if got == total:
                data = local.raw
                offset = 0
                for position in chunk:
                    size = requests[position][1]
                    out[position] = data[offset:offset + size]
                    offset += size
            else:
                for position in chunk:
                    address, size = requests[position]
                    try:
                        out[position] = mem.readbytes(address, size) or b""
                    except Exception:
                        out[position] = b""
        return out

    def _read_ptrs(self, addrs, offset):
        if not addrs:
            return []
        raws = self._batch_read([(addr + offset if addr else 0, 8) for addr in addrs])
        return [
            struct.unpack_from("<Q", raw, 0)[0] if len(raw) >= 8 else 0
            for raw in raws
        ]

    def _descriptor_classname(self, descriptor):
        if not isinstance(descriptor, int) or descriptor < _MIN_PTR or descriptor > _MAX_PTR:
            return ""
        pid = getattr(self.mem, "pid", 0) or 0
        if pid != self.descriptorpid:
            self.descriptors = {}
            self.descriptorpid = pid
        cached = self.descriptors.get(descriptor)
        if cached is not None:
            return cached
        offs = self.offs or getoffsets()
        try:
            container = self.mem.readptr(
                descriptor + offs.get("Instance.ClassName", 0x8)
            )
            name = self.mem.readstring(container) if container else ""
        except Exception:
            name = ""
        if len(self.descriptors) < 4096:
            self.descriptors[descriptor] = name
        return name

    def _scriptstate_entries(self, folder_name, limit=None):
        if not isinstance(folder_name, str) or not folder_name:
            return []
        node = self.root
        for piece in ("CoreGui", "bihost", folder_name):
            if not node or not node.addr:
                return []
            node = node.findchild(piece)
            if not node or not node.addr:
                return []
        offs = self.offs or getoffsets()
        value_off = offs.get("ObjectValue.Value", 0xA0)
        name_off = offs.get("Instance.NameContainer", 0x68)
        desc_off = offs.get("Instance.ClassDescriptor", 0x18)
        stride = instance_module.childstride
        begin, end, count = node.bounds()
        if not count:
            return []
        block = self.mem.readbytes(begin, count * stride)
        if len(block) < count * stride:
            return []
        addrs = []
        for position in range(count):
            raw = struct.unpack_from("<Q", block, position * stride)[0]
            if raw:
                addrs.append(raw)
        if not addrs:
            return []
        descriptors = self._read_ptrs(addrs, desc_off)
        wanted = []
        for addr, descriptor in zip(addrs, descriptors):
            if self._descriptor_classname(descriptor) == "ObjectValue":
                wanted.append(addr)
        if not wanted:
            return []
        requests = []
        for addr in wanted:
            requests.append((addr + name_off, 8))
            requests.append((addr + value_off, 8))
        raws = self._batch_read(requests)
        names = []
        targets = []
        for position in range(len(wanted)):
            name_raw = raws[position * 2]
            value_raw = raws[position * 2 + 1]
            names.append(struct.unpack_from("<Q", name_raw, 0)[0] if len(name_raw) >= 8 else 0)
            targets.append(struct.unpack_from("<Q", value_raw, 0)[0] if len(value_raw) >= 8 else 0)
        header_requests = []
        header_positions = []
        for position, container in enumerate(names):
            if container:
                header_requests.append((container, 24))
                header_positions.append(position)
        headers = self._batch_read(header_requests) if header_requests else []
        header_map = {}
        for offset, position in enumerate(header_positions):
            header_map[position] = headers[offset]
        entries = []
        for position, container in enumerate(names):
            raw = header_map.get(position)
            if raw is None:
                continue
            if raw and raw[0] & 1:
                try:
                    text = self.mem.readstring(container)
                except Exception:
                    text = ""
            else:
                text = _inline_name(raw)
            if text is None:
                continue
            try:
                index = int(text)
            except (TypeError, ValueError):
                continue
            target = targets[position]
            if _MIN_PTR <= target <= _MAX_PTR:
                entries.append((index, target))
        entries.sort(key=lambda item: item[0])
        if isinstance(limit, int) and not isinstance(limit, bool) and limit >= 0:
            if entries and entries[-1][0] > limit:
                entries = [item for item in entries if item[0] <= limit]
        return entries

    def _is_core_node(self, node):
        addrs = []
        while node is not None and getattr(node, "addr", 0):
            addrs.append(node.addr)
            try:
                node = node.parent()
            except Exception:
                break
        if not addrs:
            return False
        return bool(self._core_node_many([addrs[0]])[0])

    def _core_node_many(self, addrs):
        results = [False] * len(addrs)
        if not addrs:
            return results
        offs = self.offs or getoffsets()
        name_off = offs.get("Instance.NameContainer", 0x68)
        parent_off = offs.get("Instance.Parent", 0x60)
        active = []
        for position, addr in enumerate(addrs):
            if isinstance(addr, int) and _MIN_PTR <= addr <= _MAX_PTR:
                active.append((position, addr))
        for _ in range(128):
            if not active:
                break
            unique = list(dict.fromkeys(addr for _, addr in active))
            unique_index = {addr: offset for offset, addr in enumerate(unique)}
            requests = []
            for addr in unique:
                requests.append((addr + name_off, 8))
                requests.append((addr + parent_off, 8))
            raws = self._batch_read(requests)
            containers = {}
            parents = {}
            for offset, addr in enumerate(unique):
                name_raw = raws[offset * 2]
                parent_raw = raws[offset * 2 + 1]
                containers[addr] = struct.unpack_from("<Q", name_raw, 0)[0] if len(name_raw) >= 8 else 0
                parents[addr] = struct.unpack_from("<Q", parent_raw, 0)[0] if len(parent_raw) >= 8 else 0
            header_requests = []
            header_positions = []
            for offset, addr in enumerate(unique):
                container = containers[addr]
                if container:
                    header_requests.append((container, 24))
                    header_positions.append(offset)
            headers = self._batch_read(header_requests) if header_requests else []
            header_map = {}
            for offset, position in enumerate(header_positions):
                header_map[position] = headers[offset]
            following = []
            for position, addr in active:
                offset = unique_index[addr]
                raw = header_map.get(offset)
                text = None
                if raw is not None:
                    if raw and raw[0] & 1:
                        try:
                            text = self.mem.readstring(containers[addr])
                        except Exception:
                            text = ""
                    else:
                        text = _inline_name(raw)
                if text in ("CoreGui", "CorePackages"):
                    results[position] = True
                    continue
                parent = parents[addr]
                if _MIN_PTR <= parent <= _MAX_PTR:
                    following.append((position, parent))
            active = following
        return results

    def scriptstate(self, payload):
        if not isinstance(payload, dict):
            return ("", True)
        mode = payload.get("mode", "")
        include_core = bool(payload.get("include_core", False))
        limit = payload.get("count")
        entries = self._scriptstate_entries(payload.get("folder", ""), limit)
        offs = self.offs or getoffsets()
        if mode == "loaded":
            info = luastate.vm_state(self.mem, self.root, offs, core=False)
            if info is None or not info.get("mainthread"):
                return ("the script VM state is unavailable", True)
            mainthread = info["mainthread"]
            if not entries:
                return (json.dumps({"ok": True, "indices": []}), False)
            targets = [target for _, target in entries]
            descriptors = self._read_ptrs(
                targets, offs.get("Instance.ClassDescriptor", 0x18)
            )
            modules = []
            for entry, descriptor in zip(entries, descriptors):
                if self._descriptor_classname(descriptor) == "ModuleScript":
                    modules.append(entry)
            if not modules:
                return (json.dumps({"ok": True, "indices": []}), False)
            base = offs.get("ModuleScript.ModuleVmStates", 0x120)
            state = offs.get("ModuleScript.State", 0x128)
            rel = state - base
            read_len = max(0x10, rel + 1)
            raws = self._batch_read([
                (target + base, read_len) for _, target in modules
            ])
            flags = [False] * len(modules)
            core_positions = []
            core_targets = []
            for position, raw in enumerate(raws):
                loaded = False
                if len(raw) >= 0x10 and 0 <= rel < len(raw):
                    vm = struct.unpack_from("<Q", raw, 0)[0] & ~7
                    if raw[rel] == 3 and _MIN_PTR <= vm <= _MAX_PTR:
                        loaded = True
                if loaded:
                    flags[position] = True
                elif include_core:
                    core_positions.append(position)
                    core_targets.append(modules[position][1])
            if include_core and core_targets:
                coreflags = self._core_node_many(core_targets)
                for position, core in zip(core_positions, coreflags):
                    if core:
                        flags[position] = True
            indices = []
            for position, entry in enumerate(modules):
                if flags[position]:
                    indices.append(entry[0])
            return (json.dumps({"ok": True, "indices": indices}), False)
        if mode == "running":
            addresses = luastate.walk_running_scripts(
                self.mem, self.root, offs, include_core=include_core
            )
            lookup = {}
            for index, target in entries:
                lookup.setdefault(target, index)
            indices = []
            seen = set()
            for address in addresses:
                if address in seen:
                    continue
                seen.add(address)
                index = lookup.get(address)
                if index is not None:
                    indices.append(index)
            return (json.dumps({"ok": True, "indices": indices}), False)
        return ("unknown scriptstate mode", True)

    def clickrefs(self, folder_name, names=("detector", "player")):
        if not isinstance(folder_name, str) or not folder_name:
            return {}
        node = self.root
        for piece in ("CoreGui", "bihost", folder_name):
            if not node or not node.addr:
                return {}
            node = node.findchild(piece)
            if not node or not node.addr:
                return {}
        offs = self.offs or getoffsets()
        value_off = offs.get("ObjectValue.Value")
        refs = {}
        if not value_off:
            return refs
        for child in node.children():
            if child.classname() != "ObjectValue":
                continue
            name = child.name()
            if name not in names:
                continue
            target = self.mem.readptr(child.addr + value_off)
            if 0x10000 <= target <= 0x7FFFFFFFFFFF:
                refs[name] = target
        return refs

    def fireclickdetector(self, payload):
        if not isinstance(payload, dict):
            return ("fireclickdetector: invalid request", True)
        ident = payload.get("id", "")
        if not isinstance(ident, str) or not ident:
            return ("fireclickdetector: pending request is missing", True)
        raw_event = payload.get("event", "")
        if not isinstance(raw_event, str):
            return ("fireclickdetector: event name expected", True)
        names = ("MouseClick", "RightMouseClick", "MouseHoverEnter", "MouseHoverLeave")
        event_name = {name.lower(): name for name in names}.get(raw_event.lower())
        if event_name is None:
            return ("fireclickdetector: invalid event name", True)
        raw_distance = payload.get("distance", 0)
        if isinstance(raw_distance, bool):
            return ("fireclickdetector: finite distance expected", True)
        try:
            distance = float(raw_distance)
        except (TypeError, ValueError):
            return ("fireclickdetector: finite distance expected", True)
        if not math.isfinite(distance):
            return ("fireclickdetector: finite distance expected", True)
        offs = self.offs or getoffsets()
        rva = offs.get("ClickDetector.Fire" + event_name)
        if rva <= 0:
            return (f"missing ClickDetector.Fire{event_name} offset", True)
        if self.mem is None or not self.mem.valid():
            return ("fireclickdetector: roblox is not attached", True)
        base = getattr(self.mem, "base", 0) or 0
        if not base:
            return ("fireclickdetector: the Roblox module base is unavailable", True)
        size = getattr(self.mem, "size", 0) or 0
        if size and not (0 < rva < size):
            return (
                "fireclickdetector: the ClickDetector function offset is outside the module",
                True,
            )
        refs = self.clickrefs(ident)
        detector = refs.get("detector", 0)
        player = refs.get("player", 0)
        if not detector or not player:
            return (
                "fireclickdetector: pending ClickDetector reference is unavailable",
                True,
            )
        if instance(self.mem, offs, detector).classname() != "ClickDetector":
            return ("fireclickdetector: ClickDetector is no longer available", True)
        if instance(self.mem, offs, player).classname() != "Player":
            return ("fireclickdetector: LocalPlayer is no longer available", True)
        if event_name == "MouseHoverEnter":
            parent = instance(self.mem, offs, detector).parent()
            parent_address = getattr(parent, "addr", 0) if parent else 0
            if not parent_address:
                return ("fireclickdetector: ClickDetector parent is unavailable", True)
            ok, detail = nativecall.callclick(
                self.mem,
                base + rva,
                detector,
                distance,
                player,
                hover=True,
                parent=parent_address,
                hover_enter=True,
            )
        else:
            hover = event_name == "MouseHoverLeave"
            ok, detail = nativecall.callclick(
                self.mem,
                base + rva,
                detector,
                distance,
                player,
                hover=hover,
            )
        if not ok:
            return ("fireclickdetector: " + detail, True)
        return ("1", False)

    def fireproximityprompt(self, payload):
        if not isinstance(payload, dict):
            return ("fireproximityprompt: invalid request", True)
        ident = payload.get("id", "")
        if not isinstance(ident, str) or not ident:
            return ("fireproximityprompt: pending request is missing", True)
        offs = self.offs or getoffsets()
        rva = offs.get("ProximityPrompt.Fire")
        if rva <= 0:
            return ("missing ProximityPrompt.Fire offset", True)
        if self.mem is None or not self.mem.valid():
            return ("fireproximityprompt: roblox is not attached", True)
        base = getattr(self.mem, "base", 0) or 0
        if not base:
            return ("fireproximityprompt: the Roblox module base is unavailable", True)
        size = getattr(self.mem, "size", 0) or 0
        if size and not (0 < rva < size):
            return (
                "fireproximityprompt: the ProximityPrompt function offset is outside the module",
                True,
            )
        refs = self.clickrefs(ident, ("prompt",))
        prompt = refs.get("prompt", 0)
        if not prompt:
            return (
                "fireproximityprompt: pending ProximityPrompt reference is unavailable",
                True,
            )
        if instance(self.mem, offs, prompt).classname() != "ProximityPrompt":
            return ("fireproximityprompt: ProximityPrompt is no longer available", True)
        ok, detail = nativecall.callproximityprompt(
            self.mem,
            base + rva,
            prompt,
        )
        if not ok:
            return ("fireproximityprompt: " + detail, True)
        return ("1", False)

    def firetouchinterest(self, payload):
        if not isinstance(payload, dict):
            return ("firetouchinterest: invalid request", True)
        ident = payload.get("id", "")
        if not isinstance(ident, str) or not ident:
            return ("firetouchinterest: pending request is missing", True)
        raw_state = payload.get("state", 0)
        if isinstance(raw_state, bool):
            raw_state = int(raw_state)
        if not isinstance(raw_state, int) or raw_state not in (0, 1):
            return ("firetouchinterest: touch state must be 0 or 1", True)
        offs = self.offs or getoffsets()
        primitive_off = offs.get("Instance.Primitive")
        world_off = offs.get("Instance.PrimitiveWorld")
        handler_off = offs.get("Instance.TouchHandler")
        if primitive_off <= 0 or world_off <= 0 or handler_off <= 0:
            return ("missing Instance touch offsets", True)
        if self.mem is None or not self.mem.valid():
            return ("firetouchinterest: roblox is not attached", True)
        base = getattr(self.mem, "base", 0) or 0
        if not base:
            return ("firetouchinterest: the Roblox module base is unavailable", True)
        size = getattr(self.mem, "size", 0) or 0
        refs = self.clickrefs(ident, ("part1", "part2"))
        first = refs.get("part1", 0)
        second = refs.get("part2", 0)
        if not first or not second:
            return (
                "firetouchinterest: pending BasePart reference is unavailable",
                True,
            )
        if first == second:
            return ("firetouchinterest: two different BaseParts are required", True)
        if (
            instance(self.mem, offs, first).classname() == ""
            or instance(self.mem, offs, second).classname() == ""
        ):
            return ("firetouchinterest: BasePart is no longer available", True)
        first_primitive = self.mem.readptr(first + primitive_off)
        second_primitive = self.mem.readptr(second + primitive_off)
        if not (
            0x10000 <= first_primitive <= 0x7FFFFFFFFFFF
            and 0x10000 <= second_primitive <= 0x7FFFFFFFFFFF
        ):
            return ("firetouchinterest: parts have no active physics primitive", True)
        first_world = self.mem.readptr(first_primitive + world_off)
        second_world = self.mem.readptr(second_primitive + world_off)
        if not (
            0x10000 <= first_world <= 0x7FFFFFFFFFFF
            and 0x10000 <= second_world <= 0x7FFFFFFFFFFF
        ):
            return ("firetouchinterest: parts have no active physics world", True)
        if first_world != second_world:
            return ("firetouchinterest: parts belong to different physics worlds", True)
        handler = self.mem.readptr(first_world + handler_off)
        if not 0x10000 <= handler <= 0x7FFFFFFFFFFF:
            return ("firetouchinterest: the touch handler is unavailable", True)
        vtable = self.mem.readptr(handler)
        if not 0x10000 <= vtable <= 0x7FFFFFFFFFFF:
            return ("firetouchinterest: the touch handler is unavailable", True)
        target = self.mem.readptr(vtable)
        if target <= base or (size and target >= base + size):
            return ("firetouchinterest: the touch handler is unavailable", True)
        ok, detail = nativecall.calltouch(
            self.mem,
            target,
            handler,
            first_primitive,
            second_primitive,
            raw_state,
        )
        if not ok:
            return ("firetouchinterest: " + detail, True)
        return ("1", False)

    def runoperation(self, operation, payload):
        if operation == "request":
            try:
                from .. import bridge

                answer, failed = bridge.sendrequest(payload)
                return (json.dumps(answer), failed)
            except Exception as problem:
                return (str(problem), True)
        if operation == "getscriptbytecode":
            return self.scriptbytecode(payload)
        vault = self.vault
        if vault is None:
            return ("the filesystem is unavailable", True)
        path = payload.get("path", "")
        try:
            if operation == "readfile":
                return (vault.readfile(path).decode("utf-8", "replace"), False)
            if operation == "writefile":
                vault.writefile(path, payload.get("data", ""))
                return ("", False)
            if operation == "appendfile":
                vault.appendfile(path, payload.get("data", ""))
                return ("", False)
            if operation == "isfile":
                return ("true" if vault.isfile(path) else "false", False)
            if operation == "isfolder":
                return ("true" if vault.isfolder(path) else "false", False)
            if operation == "makefolder":
                vault.makefolder(path)
                return ("", False)
            if operation == "delfile":
                vault.delfile(path)
                return ("", False)
            if operation == "delfolder":
                vault.delfolder(path)
                return ("", False)
            if operation == "listfiles":
                return ("\n".join(vault.listfiles(path)), False)
            if operation == "getcustomasset":
                return (vault.getcustomasset(path), False)
            if operation == "writecustomasset":
                vault.writefile(path, payload.get("data", ""))
                return (vault.getcustomasset(path), False)
        except Exception as problem:
            return (str(problem), True)
        return ("unknown operation: " + str(operation), True)

    def loop(self):
        while self.running:
            try:
                self.step()
            except Exception as issue:
                self.error = type(issue).__name__ + ": " + str(issue)
            time.sleep(self.interval)

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
            self.thread = None

    def report(self):
        return {
            "running": self.running,
            "served": self.served,
            "error": self.error,
            "lastsource": self.lastsource,
            "lastindex": self.lastindex,
        }
