import struct

LUA_TNIL = 0
LUA_TUSERDATA = 8
LUA_TTHREAD = 9
SCRIPT_CLASSES = ("LocalScript", "ModuleScript", "Script", "CoreScript")
_MIN_PTR = 0x10000
_MAX_PTR = 0x7FFFFFFFFFFF


def _valid_ptr(addr):
    return _MIN_PTR <= addr <= _MAX_PTR


_vm_cache = {}


def _loaded_module_vm(mem, offs, node):
    if node is None or not getattr(node, "addr", 0):
        return 0
    base = offs.get("ModuleScript.ModuleVmStates", 0x120)
    state = offs.get("ModuleScript.State", 0x128)
    rel = state - base
    raw = mem.readbytes(node.addr + base, max(0x10, rel + 1))
    if len(raw) < 0x10 or rel < 0 or rel >= len(raw):
        return 0
    vm = struct.unpack_from("<Q", raw, 0)[0] & ~7
    if raw[rel] != 3 or not _valid_ptr(vm):
        return 0
    return vm


def _find_loaded_vm(mem, offs, node, depth, skip_vm=0):
    if node is None or depth < 0:
        return 0
    stack = [(node, depth)]
    while stack:
        cur, left = stack.pop()
        try:
            kind = cur.classname()
        except Exception:
            continue
        if kind == "ModuleScript":
            vm = _loaded_module_vm(mem, offs, cur)
            if vm and vm != skip_vm:
                return vm
        if left <= 0:
            continue
        try:
            for child in cur.children():
                stack.append((child, left - 1))
        except Exception:
            continue
    return 0


def discover_vms(mem, root, offs):
    key = (getattr(mem, "pid", 0), getattr(root, "addr", 0))
    cached = _vm_cache.get(key)
    if cached is not None:
        return cached
    if root is None or not getattr(root, "addr", 0):
        return (0, 0)
    core = 0
    for path in (
        ["CoreGui", "RobloxGui", "Modules", "Settings", "SettingsHub"],
        ["CoreGui", "RobloxGui", "Modules", "PlayerList", "PlayerListManager"],
    ):
        try:
            node = root.find(path)
        except Exception:
            node = None
        if node is not None:
            core = _loaded_module_vm(mem, offs, node)
            if core:
                break
    if not core:
        for name in ("CoreGui", "CorePackages"):
            try:
                node = root.findchild(name)
            except Exception:
                node = None
            if node is not None:
                core = _find_loaded_vm(mem, offs, node, 8)
                if core:
                    break
    main = 0
    try:
        players = root.findchild("Players")
    except Exception:
        players = None
    if players is not None:
        local = None
        try:
            local = players.findchild("LocalPlayer")
        except Exception:
            local = None
        if local is None:
            try:
                for child in players.children():
                    if child.classname() == "Player":
                        local = child
                        break
            except Exception:
                local = None
        if local is not None:
            main = _find_loaded_vm(mem, offs, local, 8, skip_vm=0)
            if main == core:
                main = 0
    if not main:
        for name in ("Workspace", "ReplicatedStorage", "StarterPlayer", "StarterGui"):
            try:
                node = root.findchild(name)
            except Exception:
                node = None
            if node is not None:
                main = _find_loaded_vm(mem, offs, node, 5, skip_vm=core)
                if main:
                    break
    if not main:
        main = core
    if core and main:
        _vm_cache[key] = (main, core)
    return (main, core)


def decrypt_lua_state(mem, script_context_addr, offs, state_off=None):
    if not mem or not script_context_addr:
        return 0
    enc_off = state_off if state_off is not None else offs.get("ScriptContext.EncryptedState")
    if not enc_off:
        return 0
    enc = script_context_addr + enc_off
    raw = mem.readbytes(enc, 8)
    if len(raw) < 8:
        return 0
    low_enc, high_enc = struct.unpack("<II", raw)
    key = enc & 0xFFFFFFFF
    low = key ^ low_enc
    high = key ^ high_enc
    state = (high << 32) | low
    return state if _valid_ptr(state) else 0


def find_script_context(root):
    if root is None or not root.addr:
        return None
    for child in root.children():
        name = child.name()
        if name and name.replace(" ", "").lower() == "scriptcontext":
            return child
    return None


def vm_state(mem, root, offs, core=False):
    main_vm, core_vm = discover_vms(mem, root, offs)
    lua_state = core_vm if core else main_vm
    if not _valid_ptr(lua_state):
        return None
    global_state = mem.readptr(lua_state + offs.get("LuaState.Global", 0x18))
    if not _valid_ptr(global_state):
        return None
    mainthread = mem.readptr(global_state + offs.get("GlobalState.MainThread", 0xA8))
    raw_white = mem.readbytes(global_state + offs.get("GlobalState.CurrentWhite", 0x2A), 1)
    currentwhite = raw_white[0] if raw_white else 0
    return {
        "lua_state": lua_state,
        "global": global_state,
        "mainthread": mainthread if _valid_ptr(mainthread) else lua_state,
        "currentwhite": currentwhite,
    }

def is_module_loaded(mem, instance_addr, offs, mainthread, any_vm=False):
    if not mem or not _valid_ptr(instance_addr):
        return False
    base = offs.get("ModuleScript.ModuleVmStates", 0x120)
    state = offs.get("ModuleScript.State", 0x128)
    rel = state - base
    raw = mem.readbytes(instance_addr + base, max(0x10, rel + 1))
    if len(raw) < 0x10 or rel < 0 or rel >= len(raw):
        return False
    vm = struct.unpack_from("<Q", raw, 0)[0] & ~7
    return raw[rel] == 3 and _valid_ptr(vm)

def gcpageheader(mem, page, offs):
    data_off = offs.get("LuaPage.Data", 0x40)
    if data_off < 0x40:
        data_off = 0x40
    prev_off = offs.get("LuaPage.Prev", 0x10)
    next_off = offs.get("LuaPage.Next", 0x18)
    listprev_off = offs.get("LuaPage.ListPrev", 0x0)
    listnext_off = offs.get("LuaPage.ListNext", 0x8)
    page_off = offs.get("LuaPage.PageSize", 0x20)
    block_off = offs.get("LuaPage.BlockSize", 0x24)
    free_off = offs.get("LuaPage.FreeNext", 0x30)
    busy_off = offs.get("LuaPage.BusyBlocks", 0x34)
    flags_off = offs.get("LuaPage.Flags", 0x38)
    for attempt in range(6):
        raw = mem.readbytes(page, data_off)
        if len(raw) < data_off:
            return None
        prev = struct.unpack_from("<Q", raw, prev_off)[0]
        nxt = struct.unpack_from("<Q", raw, next_off)[0]
        listprev = struct.unpack_from("<Q", raw, listprev_off)[0]
        listnext = struct.unpack_from("<Q", raw, listnext_off)[0]
        page_size = struct.unpack_from("<i", raw, page_off)[0]
        block_size = struct.unpack_from("<i", raw, block_off)[0]
        free_next = struct.unpack_from("<i", raw, free_off)[0]
        busy = struct.unpack_from("<i", raw, busy_off)[0]
        flags = struct.unpack_from("<i", raw, flags_off)[0]
        if not (data_off < page_size <= 0x40000):
            return None
        if not (8 <= block_size <= 0x10000):
            return None
        count = (page_size - data_off) // block_size
        if count <= 0:
            return None
        if flags not in (0, 1):
            return None
        if busy < 0 or busy > count:
            continue
        if free_next < -block_size or free_next > (count - 1) * block_size:
            continue
        if flags == 1:
            data = mem.readptr(page + data_off)
        else:
            data = page + data_off
        if not _valid_ptr(data):
            return None
        return {
            "page": page,
            "prev": prev,
            "next": nxt,
            "listprev": listprev,
            "listnext": listnext,
            "page_size": page_size,
            "block_size": block_size,
            "free_next": free_next,
            "busy": busy,
            "flags": flags,
            "data": data,
            "count": count,
        }
    return None


def gcpages(mem, root, offs, core=True, max_pages=16384):
    if not mem or root is None or not getattr(root, "addr", 0):
        return [], 0
    info = vm_state(mem, root, offs, core=core)
    if info is None:
        return [], 0
    global_state = info.get("global", 0)
    if not _valid_ptr(global_state):
        return [], 0
    array_off = offs.get("GlobalState.GcoPageArray", 0x1F0)
    classes = offs.get("GlobalState.GcoPageClasses", 40)
    if not array_off or not classes:
        return [], 0
    pages = {}
    def heads():
        out = []
        for index in range(classes):
            try:
                pointer = mem.readptr(global_state + array_off + index * 8)
            except Exception:
                continue
            if _valid_ptr(pointer):
                out.append(pointer)
        return out
    def walk(seed):
        seen = set()
        stack = list(seed)
        while stack and len(pages) < max_pages and len(seen) < max_pages:
            page = stack.pop()
            if not _valid_ptr(page) or page in seen:
                continue
            seen.add(page)
            try:
                header = gcpageheader(mem, page, offs)
            except Exception:
                header = None
            if header is not None:
                pages[page] = header
                links = (header["prev"], header["next"], header["listprev"], header["listnext"])
            else:
                try:
                    raw = mem.readbytes(page, 0x20)
                except Exception:
                    raw = b""
                links = ()
                if len(raw) == 0x20:
                    links = struct.unpack("<4Q", raw)
            for link in links:
                if _valid_ptr(link) and link not in seen:
                    stack.append(link)
    for cycle in range(3):
        before = len(pages)
        walk(heads())
        if cycle and len(pages) == before:
            break
    return list(pages.values()), info.get("currentwhite", 0)


def itergcblocks(mem, root, offs, core=True):
    pages, currentwhite = gcpages(mem, root, offs, core=core)
    state = {"currentwhite": currentwhite}
    free_off = offs.get("LuaPage.FreeNext", 0x30)
    for header in pages:
        block_size = header["block_size"]
        total = header["count"] * block_size
        data = header["data"]
        start = header["free_next"] + block_size
        if start < 0:
            start = 0
        if start >= total:
            continue
        processed = total
        passes = 0
        while passes < 8 and start < processed:
            passes += 1
            length = processed - start
            if length <= 0 or length > 0x800000:
                break
            try:
                region = mem.readbytes(data + start, length)
            except Exception:
                break
            if len(region) < length:
                break
            base = data + start
            for offset in range(0, length, block_size):
                if offset + 2 >= len(region):
                    break
                tag = region[offset + 1]
                if not tag:
                    continue
                if _is_dead(state, region[offset + 2]):
                    continue
                yield base + offset, tag, region, offset
            processed = start
            try:
                raw = mem.readbytes(header["page"] + free_off, 4)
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


def walkgcvalues(mem, root, offs, include_tables=False, core=True):
    values = []
    for address, tag, _region, _offset in itergcblocks(mem, root, offs, core=core):
        if tag == 7 or tag == 8 or (include_tables and tag == 6):
            values.append((address, tag))
    return values


def tableheader(mem, address, offs):
    if not _valid_ptr(address):
        return None
    raw = mem.readbytes(address, 0x30)
    if len(raw) < 0x30 or raw[1] != 6:
        return None
    sizearray = struct.unpack_from("<I", raw, offs.get("LuaTable.SizeArray", 0x8))[0]
    array = struct.unpack_from("<Q", raw, offs.get("LuaTable.Array", 0x18))[0]
    if not _valid_ptr(array):
        return None
    return sizearray, array


def tablehasmarker(mem, address, marker, offs):
    table = tableheader(mem, address, offs)
    if table is None:
        return None
    sizearray, array = table
    if sizearray < 1:
        return None
    raw = mem.readbytes(array, 16)
    if len(raw) < 16:
        return None
    value = struct.unpack_from("<Q", raw, 0)[0]
    tag = struct.unpack_from("<i", raw, 12)[0]
    if tag != 5 or not _valid_ptr(value):
        return None
    header = mem.readbytes(value, 24)
    if len(header) < 24 or header[1] != 5:
        return None
    length = struct.unpack_from("<I", header, 20)[0]
    if length != len(marker):
        return None
    try:
        data = mem.readbytes(value + 24, length)
    except Exception:
        return None
    if data != marker:
        return None
    return {"address": address, "array": array, "sizearray": sizearray}


def findtablewithmarker(mem, root, offs, marker, core=True):
    if isinstance(marker, str):
        marker = marker.encode("utf-8")
    if not marker:
        return None
    candidates = set()
    stack_off = offs.get("LuaState.Stack", 0x40)
    stack_last_off = offs.get("LuaState.StackLast", 0x28)
    for address, tag, _region, _offset in itergcblocks(mem, root, offs, core=core):
        if tag != 9:
            continue
        try:
            stack = mem.readptr(address + stack_off)
            stack_last = mem.readptr(address + stack_last_off)
        except Exception:
            continue
        if not _valid_ptr(stack) or not _valid_ptr(stack_last):
            continue
        size = stack_last - stack
        if size <= 0 or size > 0x100000:
            continue
        try:
            raw = mem.readbytes(stack, size)
        except Exception:
            continue
        if len(raw) < size:
            continue
        for offset in range(0, size - 15, 16):
            if struct.unpack_from("<i", raw, offset + 12)[0] != 6:
                continue
            value = struct.unpack_from("<Q", raw, offset)[0]
            if _valid_ptr(value):
                candidates.add(value)
    for candidate in candidates:
        try:
            found = tablehasmarker(mem, candidate, marker, offs)
        except Exception:
            continue
        if found is not None:
            return found
    return None


def pausegc(mem, root, offs, core=True):
    info = vm_state(mem, root, offs, core=core)
    if info is None:
        return None
    global_state = info.get("global", 0)
    if not _valid_ptr(global_state):
        return None
    threshold_off = offs.get("GlobalState.GcThreshold", 0x30)
    disabled_off = offs.get("GlobalState.GcDisabled", 0x28)
    try:
        raw = mem.readbytes(global_state + threshold_off, 8)
        disabled = mem.readbytes(global_state + disabled_off, 1)
    except Exception:
        return None
    if len(raw) < 8 or len(disabled) < 1:
        return None
    previous = struct.unpack("<Q", raw)[0]
    if not mem.writebytes(global_state + disabled_off, b"\x01"):
        return None
    if not mem.writebytes(global_state + threshold_off, b"\xff" * 8):
        mem.writebytes(global_state + disabled_off, disabled)
        return None
    return previous, disabled[0]


def resumegc(mem, root, offs, previous, core=True):
    info = vm_state(mem, root, offs, core=core)
    if info is None:
        return False
    global_state = info.get("global", 0)
    if not _valid_ptr(global_state):
        return False
    threshold_off = offs.get("GlobalState.GcThreshold", 0x30)
    disabled_off = offs.get("GlobalState.GcDisabled", 0x28)
    try:
        if isinstance(previous, (tuple, list)):
            threshold, disabled = previous
        else:
            threshold, disabled = previous, 0
        ok = mem.writebytes(global_state + threshold_off, struct.pack("<Q", int(threshold) & 0xFFFFFFFFFFFFFFFF))
        ok = mem.writebytes(global_state + disabled_off, bytes([int(disabled) & 0xFF])) and ok
        return bool(ok)
    except Exception:
        return False


def _read_weak_ptr(mem, userdata_addr, offs):
    if not _valid_ptr(userdata_addr):
        return 0
    script_off = offs.get("RobloxExtraSpace.Script", 0x90)
    raw = mem.readbytes(userdata_addr + script_off, 16)
    if len(raw) < 16:
        return 0
    target, control = struct.unpack("<QQ", raw)
    if not _valid_ptr(target) or not _valid_ptr(control):
        return 0
    counts = mem.readbytes(control + 0x8, 8)
    if len(counts) < 8:
        return 0
    uses, _weaks = struct.unpack("<ii", counts)
    if uses <= 0:
        return 0
    return target


def _is_dead(global_info, marked):
    other = (global_info.get("currentwhite", 0) ^ 3) & 3
    return (marked & 0x0B) == other


def _android_pages(mem, global_state, max_pages=4096):
    head = mem.readbytes(global_state, 0x700)
    if len(head) < 0x700:
        return {}

    def info(page):
        raw = mem.readbytes(page, 0x48)
        if len(raw) < 0x48:
            return None
        prev, nxt = struct.unpack_from("<QQ", raw, 0)
        ps = struct.unpack_from("<i", raw, 0x20)[0]
        bs = struct.unpack_from("<i", raw, 0x24)[0]
        busy = struct.unpack_from("<i", raw, 0x34)[0]
        flags = struct.unpack_from("<i", raw, 0x38)[0]
        if not (0 < bs <= 4096 and 0 < ps <= 0x100000 and 0 <= busy <= 100000):
            return None
        return (page, prev, nxt, ps, bs, flags)

    pages = {}
    stack = []
    for off in range(0, 0x700 - 7, 8):
        value = struct.unpack_from("<Q", head, off)[0]
        if _valid_ptr(value):
            item = info(value)
            if item is not None:
                stack.append(item)
    while stack and len(pages) < max_pages:
        item = stack.pop()
        page = item[0]
        if page in pages:
            continue
        pages[page] = item
        for neighbor in (item[1], item[2]):
            if _valid_ptr(neighbor) and neighbor not in pages:
                nxt = info(neighbor)
                if nxt is not None:
                    stack.append(nxt)
    return pages


def walk_running_scripts(mem, root, offs, include_core=False, max_pages=4096):
    if not mem or root is None or not getattr(root, "addr", 0):
        return []
    main_vm, core_vm = discover_vms(mem, root, offs)
    visit = [main_vm]
    if include_core and core_vm and core_vm not in visit:
        visit.append(core_vm)
    userdata_off = offs.get("LuaState.Userdata", 0x60)
    script_off = offs.get("RobloxExtraSpace.Script", 0x68)
    seen_scripts = set()
    addresses = []
    for lua_state in visit:
        if not _valid_ptr(lua_state):
            continue
        global_state = mem.readptr(lua_state + offs.get("LuaState.Global", 0x18))
        if not _valid_ptr(global_state):
            continue
        pages = _android_pages(mem, global_state, max_pages=max_pages)
        for page, _prev, _nxt, ps, bs, _flags in pages.values():
            if bs < 0x70 or bs > 0x1000:
                continue
            base = page + 0x40
            total = ((ps - 0x40) // bs) * bs
            if total <= 0 or total > 0x800000:
                continue
            region = mem.readbytes(base, total)
            if len(region) < total:
                continue
            for offset in range(0, total - bs + 1, bs):
                if region[offset + 1] != LUA_TTHREAD:
                    continue
                if struct.unpack_from("<Q", region, offset + 0x18)[0] != global_state:
                    continue
                userdata = struct.unpack_from("<Q", region, offset + userdata_off)[0]
                if not _valid_ptr(userdata):
                    continue
                pair = mem.readbytes(userdata + script_off, 16)
                if len(pair) < 16:
                    continue
                target, control = struct.unpack("<QQ", pair)
                if not _valid_ptr(target) or not _valid_ptr(control):
                    continue
                counts = mem.readbytes(control + 8, 8)
                if len(counts) < 8:
                    continue
                uses, _weaks = struct.unpack("<ii", counts)
                if uses <= 0 or target in seen_scripts:
                    continue
                seen_scripts.add(target)
                addresses.append(target)
    valid = []
    for addr in addresses:
        try:
            kind = _classname(mem, offs, addr)
        except Exception:
            continue
        if kind in SCRIPT_CLASSES:
            valid.append(addr)
    return valid

def _classname(mem, offs, addr):
    from .instance import instance

    return instance(mem, offs, addr).classname()


def walk_gc_instances(mem, root, offs, max_pages=4096):
    return []

def find_object_value_offset(mem, ov_addr, target_addr):
    if not mem or not ov_addr or not target_addr:
        return 0
    buf = mem.readbytes(ov_addr + 0x80, 0x100)
    if len(buf) < 16:
        return 0
    for off in range(0, len(buf) - 15, 8):
        ptr, ctrl = struct.unpack_from("<QQ", buf, off)
        if ptr == target_addr and _valid_ptr(ctrl):
            return 0x80 + off
    return 0


def write_object_value(mem, ov_addr, value_off, inst_ptr, ctrl_ptr):
    if not mem or not ov_addr or not value_off:
        return False
    counts = mem.readbytes(ctrl_ptr + 0x8, 8)
    if len(counts) < 8:
        return False
    uses, weaks = struct.unpack("<ii", counts)
    if uses <= 0 or weaks <= 0:
        return False
    if not mem.writeint(ctrl_ptr + 0xC, weaks + 1):
        return False
    return mem.writebytes(ov_addr + value_off, struct.pack("<QQ", inst_ptr, ctrl_ptr))
