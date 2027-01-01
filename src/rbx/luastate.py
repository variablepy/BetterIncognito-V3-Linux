import struct
import time

LUA_TNIL = 0
LUA_TUSERDATA = 8
LUA_TBUFFER = 10
LUA_TCLASS = 11
LUA_TAG_COUNT = 13
LUA_TTHREAD = 9
SCRIPT_CLASSES = ("LocalScript", "ModuleScript", "Script", "CoreScript")
_MIN_PTR = 0x10000
_GC_BUSY_TIMEOUT = 30.0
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
    raw_color = mem.readbytes(global_state + offs.get("GlobalState.GcState", 0x29), 2)
    gcstate = raw_color[0] if len(raw_color) >= 1 else 0
    currentwhite = raw_color[1] if len(raw_color) >= 2 else 0
    return {
        "lua_state": lua_state,
        "global": global_state,
        "mainthread": mainthread if _valid_ptr(mainthread) else lua_state,
        "gcstate": gcstate,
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


def _gcpages_for_global(mem, global_state, offs, max_pages=65536):
    if not mem or not _valid_ptr(global_state):
        return []
    array_off = offs.get("GlobalState.GcoPageArray", 0x1F0)
    classes = offs.get("GlobalState.GcoPageClasses", 40)
    if not array_off or not classes:
        return []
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
    return list(pages.values())


def gcpages(mem, root, offs, core=True, max_pages=65536):
    if not mem or root is None or not getattr(root, "addr", 0):
        return [], 0
    info = vm_state(mem, root, offs, core=core)
    if info is None:
        return [], 0
    global_state = info.get("global", 0)
    if not _valid_ptr(global_state):
        return [], 0
    return _gcpages_for_global(mem, global_state, offs, max_pages=max_pages), info.get("currentwhite", 0)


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
    script_off = offs.get("RobloxExtraSpace.Script", 0x68)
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


def _dead_bits(currentwhite, gcstate=-1):
    white = currentwhite & 3
    return white ^ 3


def _is_dead(global_info, marked):
    other = _dead_bits(
        global_info.get("currentwhite", 0), global_info.get("gcstate", -1)
    )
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

class _BufferMissing(Exception):
    pass


def _write_barrier(mem, offs, global_state, table_addr, marked_off, gcstate=1):
    if gcstate == 3:
        return True
    raw = mem.readbytes(table_addr + marked_off, 1)
    if len(raw) < 1 or not (raw[0] & 0x04):
        return True
    gray_off = offs.get("GlobalState.GrayAgain", 0x20)
    gclist_off = offs.get("LuaTable.GcList", 0x20)
    head = mem.readptr(global_state + gray_off)
    if not mem.writeptr(table_addr + gclist_off, head):
        return False
    if not mem.writeptr(global_state + gray_off, table_addr):
        return False
    return mem.writeuint8(table_addr + marked_off, raw[0] & 0xFB)


def _collect_root_priority(mem, offs, threads, currentwhite, buffer_addr, gcstate=1):
    stack_off = offs.get("LuaState.Stack", 0x40)
    top_off = offs.get("LuaState.Top", 0x38)
    stack_last_off = offs.get("LuaState.StackLast", 0x28)
    tt_off = offs.get("TValue.Type", 0xC)
    type_off = offs.get("GCObject.Type", 0x1)
    marked_off = offs.get("LuaObject.Marked", 0x2)
    header_len = max(stack_off + 8, top_off + 8, stack_last_off + 8)
    other = _dead_bits(currentwhite, gcstate)
    result = {}
    visited = set()
    total_bytes = 0
    for thread in threads:
        if thread in visited or len(visited) >= 8192:
            continue
        visited.add(thread)
        raw = mem.readbytes(thread, header_len)
        if len(raw) < header_len:
            continue
        stack = struct.unpack_from("<Q", raw, stack_off)[0]
        top = struct.unpack_from("<Q", raw, top_off)[0]
        stack_last = struct.unpack_from("<Q", raw, stack_last_off)[0]
        if not (_valid_ptr(stack) and _valid_ptr(top)):
            continue
        if top <= stack or (stack_last >= stack and top > stack_last):
            continue
        size = top - stack
        if size > 0x100000:
            continue
        if total_bytes + size > 64 << 20:
            break
        total_bytes += size
        size -= size % 16
        region = mem.readbytes(stack, size)
        refs = {}
        contains_buffer = False
        for position in range(0, len(region) - 15, 16):
            tag = struct.unpack_from("<i", region, position + tt_off)[0]
            if tag < 6 or tag > 8:
                continue
            address = struct.unpack_from("<Q", region, position)[0]
            if not _valid_ptr(address):
                continue
            if address == buffer_addr and tag == 6:
                contains_buffer = True
            if address in refs:
                continue
            head = mem.readbytes(address, 3)
            if len(head) < 3 or head[type_off] != tag:
                continue
            if (head[marked_off] & 0x0B) == other:
                continue
            refs[address] = tag
        if contains_buffer:
            return refs
        for address, tag in refs.items():
            if address not in result:
                result[address] = tag
    return result


def _collect_gc_pages(mem, global_state, offs, currentwhite, include_tables, capacity, marker, gcstate=1):
    page_size_off = offs.get("LuaPage.PageSize", 0x20)
    block_size_off = offs.get("LuaPage.BlockSize", 0x24)
    free_next_off = offs.get("LuaPage.FreeNext", 0x30)
    busy_off = offs.get("LuaPage.BusyBlocks", 0x34)
    flags_off = offs.get("LuaPage.Flags", 0x38)
    data_off = offs.get("LuaPage.Data", 0x40)
    size_off = offs.get("LuaTable.SizeArray", 0x8)
    array_off = offs.get("LuaTable.Array", 0x18)
    marked_off = offs.get("LuaObject.Marked", 0x2)
    type_off = offs.get("GCObject.Type", 0x1)
    marker_bits = struct.unpack("<Q", struct.pack("<d", float(marker)))[0]
    other = _dead_bits(currentwhite, gcstate)
    limit = capacity
    functions = []
    tables = []
    userdatas = []
    seen = set()
    buffer_addr = 0
    buffer_array = 0
    threads = []
    max_pages = 65536
    header_len = data_off + 8

    def scan_page(page):
        nonlocal buffer_addr, buffer_array
        if not _valid_ptr(page) or page in seen or len(seen) >= max_pages:
            return
        seen.add(page)
        header = mem.readbytes(page, header_len)
        if len(header) < header_len:
            return
        page_size = struct.unpack_from("<i", header, page_size_off)[0]
        block_size = struct.unpack_from("<i", header, block_size_off)[0]
        free_next = struct.unpack_from("<i", header, free_next_off)[0]
        busy_blocks = struct.unpack_from("<i", header, busy_off)[0]
        flags = struct.unpack_from("<i", header, flags_off)[0]
        if (
            page_size < 0x100
            or page_size > 0x1000000
            or block_size < 16
            or block_size > 0x1000
            or block_size > page_size - data_off
        ):
            return
        blocks = (page_size - data_off) // block_size
        if blocks <= 0:
            return
        if free_next < -block_size or free_next > (blocks - 1) * block_size:
            return
        start = free_next + block_size
        if start < 0:
            start = 0
        finish = blocks * block_size
        if start >= finish or finish > 0x1000000 or busy_blocks <= 0:
            return
        if flags == 1:
            data = struct.unpack_from("<Q", header, data_off)[0]
        else:
            data = page + data_off
        if not _valid_ptr(data):
            return
        region = mem.readbytes(data, finish)
        region_len = len(region)
        if region_len <= start + 2:
            return
        for offset in range(start, finish, block_size):
            if offset + 3 > region_len:
                break
            tag = region[offset + type_off]
            addr = data + offset
            if tag == 9:
                if (
                    len(threads) < 8192
                    and (region[offset + marked_off] & 0x0B) != other
                ):
                    threads.append(addr)
                continue
            if tag < 6 or tag > 8:
                continue
            if tag == 6:
                is_buffer = False
                if (
                    not buffer_array
                    and offset + size_off + 4 <= region_len
                    and offset + array_off + 8 <= region_len
                ):
                    size = struct.unpack_from("<i", region, offset + size_off)[0]
                    if size == capacity:
                        array = struct.unpack_from("<Q", region, offset + array_off)[0]
                        if _valid_ptr(array):
                            head = mem.readbytes(array, 16)
                            if (
                                len(head) == 16
                                and struct.unpack_from("<Q", head, 0)[0] == marker_bits
                                and struct.unpack_from("<i", head, 12)[0] == 3
                            ):
                                buffer_addr = addr
                                buffer_array = array
                                is_buffer = True
                if is_buffer:
                    continue
                if (region[offset + marked_off] & 0x0B) == other:
                    continue
                if include_tables and len(tables) < limit:
                    tables.append(addr)
                continue
            if (region[offset + marked_off] & 0x0B) == other:
                continue
            if tag == 7:
                if len(functions) < limit:
                    functions.append(addr)
            elif tag == 8:
                if len(userdatas) < limit:
                    userdatas.append(addr)

    for header in _gcpages_for_global(mem, global_state, offs, max_pages=max_pages):
        if len(seen) >= max_pages:
            break
        scan_page(header["page"])

    if not buffer_array:
        raise _BufferMissing()

    priority = _collect_root_priority(
        mem, offs, threads, currentwhite, buffer_addr, gcstate
    )
    priority_functions = []
    priority_tables = []
    priority_userdatas = []
    priority_sets = {6: set(), 7: set(), 8: set()}
    for address, tag in priority.items():
        if address == buffer_addr:
            continue
        if tag == 7:
            priority_functions.append(address)
            priority_sets[7].add(address)
        elif tag == 6:
            if include_tables:
                priority_tables.append(address)
                priority_sets[6].add(address)
        elif tag == 8:
            priority_userdatas.append(address)
            priority_sets[8].add(address)
    if priority_functions:
        functions = priority_functions + [
            address for address in functions if address not in priority_sets[7]
        ]
    if priority_tables:
        tables = priority_tables + [
            address for address in tables if address not in priority_sets[6]
        ]
    if priority_userdatas:
        userdatas = priority_userdatas + [
            address for address in userdatas if address not in priority_sets[8]
        ]

    groups = []
    if include_tables:
        fn_quota = limit // 2
        table_quota = limit // 2
        primary_functions = functions[:fn_quota]
        primary_tables = tables[:table_quota]
        remaining = limit - len(primary_functions) - len(primary_tables)
        extra_functions = functions[fn_quota:fn_quota + remaining]
        remaining -= len(extra_functions)
        extra_tables = tables[table_quota:table_quota + remaining]
        remaining -= len(extra_tables)
        extra_userdatas = userdatas[:remaining]
        groups = (
            (primary_functions, 7),
            (primary_tables, 6),
            (extra_functions, 7),
            (extra_tables, 6),
            (extra_userdatas, 8),
        )
    else:
        fn_quota = limit * 3 // 4
        userdata_quota = limit // 4
        primary_functions = functions[:fn_quota]
        primary_userdatas = userdatas[:userdata_quota]
        remaining = limit - len(primary_functions) - len(primary_userdatas)
        extra_functions = functions[fn_quota:fn_quota + remaining]
        remaining -= len(extra_functions)
        extra_userdatas = userdatas[userdata_quota:userdata_quota + remaining]
        groups = (
            (primary_functions, 7),
            (primary_userdatas, 8),
            (extra_functions, 7),
            (extra_userdatas, 8),
        )

    count = sum(len(addrs) for addrs, _ in groups)
    if count <= 0:
        return 0
    payload = bytearray(count * 16)
    pack_into = struct.Struct("<QiI").pack_into
    position = 0
    for addrs, tag in groups:
        for addr in addrs:
            pack_into(payload, position, addr, 0, tag)
            position += 16
    if not mem.writebytes(buffer_array, payload):
        raise ValueError("getgc: the result buffer could not be written")
    if not _write_barrier(mem, offs, global_state, buffer_addr, marked_off, gcstate):
        raise ValueError("getgc: the result buffer barrier failed")
    return count


def _pause_gc(mem, global_state, offs, context="getgc"):
    threshold_off = offs.get("GlobalState.GcThreshold", 0x30)
    disabled_off = offs.get("GlobalState.GcDisabled", 0x28)
    white_off = offs.get("GlobalState.CurrentWhite", 0x2A)
    header_len = max(threshold_off + 8, white_off + 1)
    raw = mem.readbytes(global_state, header_len)
    if len(raw) < header_len:
        raise ValueError(context + ": the GC state is unreadable")
    saved_threshold = struct.unpack_from("<Q", raw, threshold_off)[0]
    saved_disabled = raw[disabled_off]
    if not mem.writebytes(global_state + disabled_off, b"\x01"):
        raise ValueError(context + ": the GC could not be paused")
    if not mem.writebytes(global_state + threshold_off, b"\xff" * 8):
        mem.writebytes(global_state + disabled_off, bytes([saved_disabled]))
        raise ValueError(context + ": the GC could not be paused")
    return saved_threshold, saved_disabled


def _restore_gc(mem, global_state, offs, saved_threshold, saved_disabled, context="getgc"):
    threshold_off = offs.get("GlobalState.GcThreshold", 0x30)
    total_off = offs.get("GlobalState.TotalBytes", 0x38)
    disabled_off = offs.get("GlobalState.GcDisabled", 0x28)
    raw_total = mem.readbytes(global_state + total_off, 8)
    total = struct.unpack("<Q", raw_total)[0] if len(raw_total) >= 8 else 0
    headroom = total + (1 << 20)
    if headroom > 0xFFFFFFFFFFFFFFFF:
        headroom = 0xFFFFFFFFFFFFFFFF
    threshold = saved_threshold if saved_threshold > headroom else headroom
    error = ""
    if not mem.writebytes(global_state + threshold_off, struct.pack("<Q", threshold)):
        error = context + ": the GC threshold could not be restored"
    if not mem.writebytes(global_state + disabled_off, bytes([saved_disabled])):
        error = error or (context + ": the GC state could not be restored")
    return error


def _collect_state(mem, root, offs, core, include_tables, capacity, marker):
    info = vm_state(mem, root, offs, core=core)
    if info is None:
        return None
    global_state = info["global"]
    state_off = offs.get("GlobalState.GcState", 0x29)
    white_off = offs.get("GlobalState.CurrentWhite", 0x2A)
    disabled_off = offs.get("GlobalState.GcDisabled", 0x28)
    threshold_off = offs.get("GlobalState.GcThreshold", 0x30)
    saved_threshold, saved_disabled = _pause_gc(mem, global_state, offs)
    restore_error = ""
    count = 0
    try:
        deadline = time.monotonic() + _GC_BUSY_TIMEOUT
        while True:
            raw_state = mem.readbytes(global_state + state_off, 1)
            if len(raw_state) < 1:
                raise ValueError("getgc: the GC state is unreadable")
            if raw_state[0] != 3:
                break
            if time.monotonic() >= deadline:
                raise ValueError("getgc: the GC is busy")
            time.sleep(0.001)
        mem.writebytes(global_state + disabled_off, b"\x01")
        mem.writebytes(global_state + threshold_off, b"\xff" * 8)
        for attempt in range(2):
            raw = mem.readbytes(global_state + disabled_off, white_off - disabled_off + 1)
            if len(raw) < white_off - disabled_off + 1:
                raise ValueError("getgc: the GC color is unreadable")
            gcstate = raw[state_off - disabled_off]
            white = raw[white_off - disabled_off]
            try:
                count = _collect_gc_pages(
                    mem,
                    global_state,
                    offs,
                    white,
                    include_tables,
                    capacity,
                    marker,
                    gcstate,
                )
            except _BufferMissing:
                if attempt == 1:
                    raise
                time.sleep(0.005)
                continue
            raw_after = mem.readbytes(global_state + state_off, 2)
            if (
                len(raw_after) == 2
                and raw_after[0] == gcstate
                and raw_after[1] == white
            ):
                break
            if attempt == 1:
                raise ValueError("getgc: the heap changed during collection")
    finally:
        restore_error = _restore_gc(
            mem, global_state, offs, saved_threshold, saved_disabled
        )
    if restore_error:
        raise ValueError(restore_error)
    return count


def collect_gc_objects(mem, root, offs, include_tables, capacity, marker):
    if not mem or not root or not getattr(root, "addr", 0):
        raise ValueError("getgc: the executor is not attached")
    available = False
    for core in (True, False):
        try:
            result = _collect_state(mem, root, offs, core, include_tables, capacity, marker)
        except _BufferMissing:
            available = True
            continue
        if result is None:
            continue
        available = True
        return result
    if not available:
        raise ValueError("getgc: the Lua state is unavailable")
    raise ValueError("getgc: the result buffer was not found")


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


LUA_TBOOLEAN = 1
LUA_TNUMBER = 3
LUA_TSTRING = 5
LUA_TTABLE = 6
LUA_TFUNCTION = 7
LUA_TTHREAD = 9
LUA_TOBJECT = 12
LUA_TDEADKEY = 13
LUA_TPROTO = 14
LUA_TUPVAL = 15


def _tvalue_parts(raw):
    if len(raw) < 16:
        return 0, -1
    payload = struct.unpack_from("<Q", raw, 0)[0]
    tag = struct.unpack_from("<i", raw, 12)[0]
    return payload, tag


def _constant_value(raw):
    if len(raw) < 16:
        return b"\x00" * 16
    _payload, tag = _tvalue_parts(raw)
    if tag == LUA_TTABLE or tag == LUA_TFUNCTION or tag >= LUA_TDEADKEY:
        return b"\x00" * 16
    return raw


_debug_vm_cache = {}


def _debug_vms(mem, root, offs):
    key = (getattr(mem, "pid", 0), getattr(root, "addr", 0))
    now = time.monotonic()
    cached = _debug_vm_cache.get(key)
    if cached is not None and now - cached[0] < 5.0:
        return cached[1]
    result = []
    seen = set()
    for core in (True, False):
        try:
            info = vm_state(mem, root, offs, core=core)
        except Exception:
            info = None
        if info is None:
            continue
        key = info.get("global")
        if not key or key in seen:
            continue
        seen.add(key)
        result.append(info)
    _debug_vm_cache[key] = (now, result)
    return result


def _scan_markers(mem, info, offs, wanted, found, capacities):
    global_state = info["global"]
    page_size_off = offs.get("LuaPage.PageSize", 0x20)
    block_size_off = offs.get("LuaPage.BlockSize", 0x24)
    free_next_off = offs.get("LuaPage.FreeNext", 0x30)
    busy_off = offs.get("LuaPage.BusyBlocks", 0x34)
    flags_off = offs.get("LuaPage.Flags", 0x38)
    data_off = offs.get("LuaPage.Data", 0x40)
    size_off = offs.get("LuaTable.SizeArray", 0x8)
    array_off = offs.get("LuaTable.Array", 0x18)
    marked_off = offs.get("LuaObject.Marked", 0x2)
    table_size = offs.get("LuaTable.Size", 0x30)
    type_off = offs.get("GCObject.Type", 0x1)
    other = _dead_bits(info.get("currentwhite", 0), info.get("gcstate", -1))
    seen = set()
    max_pages = 65536
    header_len = data_off + 8

    def remaining():
        return len(found) < len(wanted)

    def scan_page(page):
        if not _valid_ptr(page) or page in seen or len(seen) >= max_pages or not remaining():
            return
        seen.add(page)
        header = mem.readbytes(page, header_len)
        if len(header) < header_len:
            return
        page_size = struct.unpack_from("<i", header, page_size_off)[0]
        block_size = struct.unpack_from("<i", header, block_size_off)[0]
        free_next = struct.unpack_from("<i", header, free_next_off)[0]
        busy_blocks = struct.unpack_from("<i", header, busy_off)[0]
        flags = struct.unpack_from("<i", header, flags_off)[0]
        if block_size != table_size or busy_blocks <= 0:
            return
        if page_size < 0x100 or page_size > 0x1000000 or table_size > page_size - data_off:
            return
        blocks = (page_size - data_off) // block_size
        if blocks <= 0:
            return
        if free_next < -block_size or free_next > (blocks - 1) * block_size:
            return
        start = free_next + block_size
        if start < 0:
            start = 0
        finish = blocks * block_size
        if start >= finish or finish > 0x1000000:
            return
        if flags == 1:
            data = struct.unpack_from("<Q", header, data_off)[0]
        else:
            data = page + data_off
        if not _valid_ptr(data):
            return
        region = mem.readbytes(data, finish)
        region_len = len(region)
        if region_len <= start + 3:
            return
        for offset in range(start, finish, block_size):
            if not remaining():
                break
            if offset + table_size > region_len:
                break
            if region[offset + type_off] != LUA_TTABLE:
                continue
            if (region[offset + marked_off] & 0x0B) == other:
                continue
            size = struct.unpack_from("<i", region, offset + size_off)[0]
            if size not in capacities:
                continue
            array = struct.unpack_from("<Q", region, offset + array_off)[0]
            if not _valid_ptr(array):
                continue
            head = mem.readbytes(array, 16)
            if len(head) < 16:
                continue
            marker = wanted.get(head[:8])
            if marker is None or marker in found:
                continue
            if struct.unpack_from("<i", head, 12)[0] != LUA_TNUMBER:
                continue
            found[marker] = {
                "table": data + offset,
                "array": array,
                "size": size,
                "vm": info,
            }

    for header in _gcpages_for_global(mem, global_state, offs, max_pages=max_pages):
        if not remaining() or len(seen) >= max_pages:
            break
        scan_page(header["page"])


class _DebugGc:
    def __init__(self, mem, global_state, offs):
        self.mem = mem
        self.global_state = global_state
        self.offs = offs
        self.threshold_off = offs.get("GlobalState.GcThreshold", 0x30)
        self.disabled_off = offs.get("GlobalState.GcDisabled", 0x28)
        self.state_off = offs.get("GlobalState.GcState", 0x29)
        self.white_off = offs.get("GlobalState.CurrentWhite", 0x2A)
        self.gcstate = 0
        self.currentwhite = 0
        self.saved_threshold = 0
        self.saved_disabled = 0
        self.paused = False

    def pause(self):
        self.saved_threshold, self.saved_disabled = _pause_gc(
            self.mem, self.global_state, self.offs, "debug"
        )
        self.paused = True
        try:
            deadline = time.monotonic() + _GC_BUSY_TIMEOUT
            while True:
                raw = self.mem.readbytes(self.global_state + self.state_off, 1)
                if len(raw) < 1:
                    raise ValueError("debug: the GC state is unreadable")
                if raw[0] != 3:
                    break
                if time.monotonic() >= deadline:
                    raise ValueError("debug: the GC is busy")
                time.sleep(0.001)
            if not self.mem.writebytes(self.global_state + self.disabled_off, b"\x01"):
                raise ValueError("debug: the GC could not be paused")
            if not self.mem.writebytes(self.global_state + self.threshold_off, b"\xff" * 8):
                raise ValueError("debug: the GC could not be paused")
            raw = self.mem.readbytes(self.global_state + self.state_off, 2)
            if len(raw) < 2:
                raise ValueError("debug: the GC state is unreadable")
            self.gcstate = raw[0]
            self.currentwhite = raw[1]
        except BaseException:
            self.restore()
            raise

    def restore(self):
        if not self.paused:
            return ""
        self.paused = False
        return _restore_gc(
            self.mem,
            self.global_state,
            self.offs,
            self.saved_threshold,
            self.saved_disabled,
            "debug",
        )


def _debug_markers(body, count):
    token = body.get("token", "")
    if not isinstance(token, str):
        raise ValueError("debug: invalid channel token")
    compact = token.replace("-", "")
    if len(compact) != 32:
        raise ValueError("debug: invalid channel token")
    markers = []
    try:
        for index in range(count):
            markers.append(int(compact[index * 8:(index + 1) * 8], 16))
    except ValueError:
        raise ValueError("debug: invalid channel token") from None
    if len(set(markers)) != count:
        raise ValueError("debug: invalid channel token")
    capacities = body.get("capacities")
    if not isinstance(capacities, list) or len(capacities) != count:
        raise ValueError("debug: invalid channel capacities")
    caps = []
    for value in capacities:
        if isinstance(value, bool):
            raise ValueError("debug: invalid channel capacities")
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        if not isinstance(value, int) or value < 1 or value > 0x100000:
            raise ValueError("debug: invalid channel capacities")
        caps.append(value)
    return markers, caps


def _debug_run(mem, root, offs, body, count, callback):
    if not isinstance(body, dict):
        raise ValueError("debug: invalid request")
    markers, caps = _debug_markers(body, count)
    vms = _debug_vms(mem, root, offs)
    if not vms:
        raise ValueError("debug: the Lua state is unavailable")
    guards = []
    failure = None
    try:
        for info in vms:
            guard = _DebugGc(mem, info["global"], offs)
            guard.pause()
            info["currentwhite"] = guard.currentwhite
            info["gcstate"] = guard.gcstate
            guards.append(guard)
        wanted = {}
        for marker in markers:
            wanted[struct.pack("<d", float(marker))] = marker
        found = {}
        capacity_set = set(caps)
        for info in vms:
            if len(found) == len(markers):
                break
            _scan_markers(mem, info, offs, wanted, found, capacity_set)
        if len(found) != len(markers):
            raise ValueError("debug: the channel was not found")
        channels = [found[marker] for marker in markers]
        vm = channels[0]["vm"]
        for channel in channels[1:]:
            if channel["vm"]["global"] != vm["global"]:
                raise ValueError("debug: the channels are in different Lua states")
        guard = next(
            guard
            for guard, info in zip(guards, vms)
            if info["global"] == vm["global"]
        )
        result = callback(channels, vm, guard)
    except BaseException as problem:
        failure = problem
        raise
    finally:
        problem = ""
        for guard in reversed(guards):
            text = guard.restore()
            if text and not problem:
                problem = text
        if problem and failure is None:
            raise ValueError(problem)
    return result


def _channel_read(mem, channel, slot=2):
    raw = mem.readbytes(channel["array"] + (slot - 1) * 16, 16)
    if len(raw) < 16:
        raise ValueError("debug: the channel value could not be read")
    return raw


def _channel_write(mem, offs, guard, channel, raw, slot=2):
    address = channel["array"] + (slot - 1) * 16
    if not mem.writebytes(address, raw):
        raise ValueError("debug: the channel value could not be written")
    marked_off = offs.get("LuaObject.Marked", 0x2)
    if not _write_barrier(
        mem, offs, guard.global_state, channel["table"], marked_off, guard.gcstate
    ):
        raise ValueError("debug: the channel barrier failed")


def _gray_container(mem, offs, guard, addr):
    if not _valid_ptr(addr):
        return True
    type_off = offs.get("GCObject.Type", 0x1)
    marked_off = offs.get("LuaObject.Marked", 0x2)
    head = mem.readbytes(addr, 3)
    if len(head) < 3:
        return False
    tt = head[type_off]
    if tt == LUA_TTABLE:
        gclist_off = offs.get("LuaTable.GcList", 0x20)
    elif tt in (LUA_TFUNCTION, 11, 12):
        gclist_off = offs.get("Closure.GcList", 0x8)
    elif tt == LUA_TTHREAD:
        gclist_off = offs.get("LuaState.GcList", 0x10)
    elif tt == LUA_TPROTO:
        gclist_off = offs.get("Proto.GcList", 0x88)
    else:
        return True
    marked = head[marked_off]
    if not (marked & 0x04):
        return True
    gray_off = offs.get("GlobalState.GrayAgain", 0x20)
    old = mem.readptr(guard.global_state + gray_off)
    if not mem.writeptr(addr + gclist_off, old):
        return False
    if not mem.writeptr(guard.global_state + gray_off, addr):
        return False
    return mem.writeuint8(addr + marked_off, marked & 0xFB)


def _barrier_upvalue(mem, offs, guard, closure_addr, container):
    if container == 0:
        return True
    if container > 0:
        marked_off = offs.get("LuaObject.Marked", 0x2)
        head = mem.readbytes(container + marked_off, 1)
        if len(head) < 1:
            return False
        if not (head[0] & 0x03):
            newmark = (head[0] & 0xF8) | (guard.currentwhite & 0x03)
            if not mem.writeuint8(container + marked_off, newmark):
                return False
    return _gray_container(mem, offs, guard, closure_addr)


def _closure_fields(mem, offs, closure_addr):
    is_c = mem.readbytes(closure_addr + offs.get("Closure.IsC", 0x3), 1)
    count = mem.readbytes(closure_addr + offs.get("Closure.NuPvalues", 0x5), 1)
    if len(is_c) < 1 or len(count) < 1:
        raise ValueError("debug: the closure could not be read")
    return is_c[0] != 0, count[0]


def _closure_proto(mem, offs, closure_addr):
    is_c, _count = _closure_fields(mem, offs, closure_addr)
    if is_c:
        raise ValueError("debug: C closures carry no prototype")
    proto = mem.readptr(closure_addr + offs.get("Closure.Proto", 0x18))
    if not _valid_ptr(proto):
        raise ValueError("debug: the closure has no prototype")
    return proto


def _proto_constants(mem, offs, proto):
    base = mem.readptr(proto + offs.get("Proto.Constants", 0x60))
    raw = mem.readbytes(proto + offs.get("Proto.SizeK", 0xA8), 4)
    if len(raw) < 4:
        raise ValueError("debug: the prototype constants could not be read")
    count = struct.unpack("<i", raw)[0]
    if count < 0 or count > 0x100000 or (count > 0 and not _valid_ptr(base)):
        raise ValueError("debug: the prototype constants could not be read")
    return base, count


def _proto_children(mem, offs, proto):
    raw = mem.readbytes(proto + offs.get("Proto.SizeChildren", 0x9C), 4)
    if len(raw) < 4:
        raise ValueError("debug.getproto: the nested prototypes could not be read")
    count = struct.unpack("<i", raw)[0]
    if count < 0 or count > 0x10000:
        raise ValueError("debug.getproto: the nested prototypes could not be read")
    children = mem.readptr(proto + offs.get("Proto.Children", 0x90))
    if count > 0 and not _valid_ptr(children):
        raise ValueError("debug.getproto: the nested prototypes could not be read")
    return children, count


_MASK64 = 0xFFFFFFFFFFFFFFFF
_PROTO_META_SLOTS = 9


def _number_tvalue(value):
    return struct.pack("<d", float(value)) + b"\x00" * 4 + struct.pack("<i", LUA_TNUMBER)


def _string_tvalue(pointer):
    if not pointer:
        return b"\x00" * 16
    return struct.pack("<Q", pointer) + b"\x00" * 4 + struct.pack("<i", LUA_TSTRING)


def _decode_pointer(mem, addr, offset, scheme):
    stored = mem.readptr(addr + offset)
    field = addr + offset
    if scheme == "sub":
        value = (stored - field) & _MASK64
    elif scheme == "rsub":
        value = (field - stored) & _MASK64
    elif scheme == "xor":
        value = (stored ^ field) & _MASK64
    else:
        value = (stored + field) & _MASK64
    return value if _valid_ptr(value) else 0


def _string_pointer(mem, offs, pointer):
    if not _valid_ptr(pointer):
        return 0
    data_off = offs.get("TString.Data", 0x18)
    type_off = offs.get("GCObject.Type", 0x1)
    head = mem.readbytes(pointer, data_off)
    if len(head) < data_off or head[type_off] != LUA_TSTRING:
        return 0
    length = struct.unpack_from("<I", head, offs.get("TString.Length", 0x14))[0]
    if length > 0x100000:
        return 0
    return pointer


def _proto_codehash(mem, offs, proto, sizecode):
    value = 2166136261
    if sizecode > 0:
        if sizecode > 0x100000:
            raise ValueError("debug: invalid prototype code size")
        code = mem.readptr(proto + offs.get("Proto.Code", 0x68))
        if not _valid_ptr(code):
            raise ValueError("debug: the prototype code could not be read")
        blob = mem.readbytes(code, sizecode * 4)
        if len(blob) < sizecode * 4:
            raise ValueError("debug: the prototype code could not be read")
        for byte in blob:
            value ^= byte
            value = (value * 16777619) & 0xFFFFFFFF
    return value if value <= 0x7FFFFFFF else value - 0x100000000


def _proto_meta(mem, offs, proto):
    if not _valid_ptr(proto):
        raise ValueError("debug: prototype is no longer available")
    type_off = offs.get("GCObject.Type", 0x1)
    header_end = offs.get("Proto.SizeChildren", 0x9C) + 4
    if header_end < 0xB8:
        header_end = 0xB8
    header = mem.readbytes(proto, header_end)
    if len(header) < header_end or header[type_off] != LUA_TPROTO:
        raise ValueError("debug: prototype is no longer available")
    linedefined = struct.unpack_from("<i", header, offs.get("Proto.LineDefined", 0xB0))[0]
    sizecode = struct.unpack_from("<i", header, offs.get("Proto.SizeCode", 0xB4))[0]
    childcount = struct.unpack_from("<i", header, offs.get("Proto.SizeChildren", 0x9C))[0]
    if sizecode < 0 or childcount < 0 or childcount > 0x10000:
        raise ValueError("debug: the prototype could not be read")
    debugname = mem.readptr(proto + offs.get("Proto.DebugName", 0x48))
    source = mem.readptr(proto + offs.get("Proto.Source", 0x8))
    return {
        "addr": proto,
        "name_ptr": _string_pointer(mem, offs, debugname),
        "source_ptr": _string_pointer(mem, offs, source),
        "linedefined": linedefined,
        "numparams": header[offs.get("Proto.NumParams", 0x4)],
        "is_vararg": header[offs.get("Proto.IsVararg", 0x5)],
        "nups": header[offs.get("Proto.Nups", 0x6)],
        "codehash": _proto_codehash(mem, offs, proto, sizecode),
        "childcount": childcount,
    }


def _meta_tvalues(meta):
    return (
        _number_tvalue(meta["addr"])
        + _string_tvalue(meta["name_ptr"])
        + _string_tvalue(meta["source_ptr"])
        + _number_tvalue(meta["linedefined"])
        + _number_tvalue(meta["numparams"])
        + _number_tvalue(meta["is_vararg"])
        + _number_tvalue(meta["nups"])
        + _number_tvalue(meta["codehash"])
        + _number_tvalue(meta["childcount"])
    )


def _write_meta_channel(mem, offs, guard, channel, metas):
    needed = 1 + len(metas) * _PROTO_META_SLOTS
    size_raw = mem.readbytes(channel["table"] + offs.get("LuaTable.SizeArray", 0x8), 4)
    if len(size_raw) < 4:
        raise ValueError("debug: the metadata buffer could not be read")
    capacity = struct.unpack("<i", size_raw)[0]
    array = channel["array"]
    if not _valid_ptr(array) or capacity < needed or capacity <= 1:
        raise ValueError("debug: the metadata buffer could not be read")
    if not metas:
        return
    data = b"".join(_meta_tvalues(meta) for meta in metas)
    if not mem.writebytes(array + 16, data):
        raise ValueError("debug: the metadata could not be copied")
    marked_off = offs.get("LuaObject.Marked", 0x2)
    if not _write_barrier(
        mem, offs, guard.global_state, channel["table"], marked_off, guard.gcstate
    ):
        raise ValueError("debug: the metadata could not be copied")


def _requested_proto(mem, offs, body):
    if "proto" not in body or body.get("proto") is None:
        return None
    value = body.get("proto")
    if isinstance(value, bool):
        raise ValueError("debug: prototype is no longer available")
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if not isinstance(value, int) or not _valid_ptr(value):
        raise ValueError("debug: prototype is no longer available")
    type_off = offs.get("GCObject.Type", 0x1)
    head = mem.readbytes(value + type_off, 1)
    if len(head) < 1 or head[0] != LUA_TPROTO:
        raise ValueError("debug: prototype is no longer available")
    return value


def _target_proto(mem, offs, channels, body, context):
    proto = _requested_proto(mem, offs, body)
    if proto is not None:
        return proto
    raw = _channel_read(mem, channels[0])
    payload, tag = _tvalue_parts(raw)
    if tag != LUA_TFUNCTION or not _valid_ptr(payload):
        raise ValueError(context + ": function expected")
    return _closure_proto(mem, offs, payload)


def _upvalue_target(mem, offs, slot_addr):
    type_off = offs.get("GCObject.Type", 0x1)
    raw = mem.readbytes(slot_addr, 16)
    if len(raw) < 16:
        raise ValueError("debug: the upvalue could not be read")
    payload, tag = _tvalue_parts(raw)
    if tag < LUA_TPROTO or not _valid_ptr(payload):
        return slot_addr, -1
    object_tag = mem.readbytes(payload + type_off, 1)
    if len(object_tag) < 1 or object_tag[0] != tag:
        return slot_addr, -1
    target = mem.readptr(payload + offs.get("UpVal.Value", 0x08))
    if not _valid_ptr(target):
        return 0, 0
    own = payload + offs.get("UpVal.OwnValue", 0x10)
    return target, payload if target == own else 0


def _debug_index(body, message):
    value = body.get("index")
    if isinstance(value, bool):
        raise ValueError(message)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    raise ValueError(message)


def debug_nups(mem, root, offs, body):
    def run(channels, vm, guard):
        raw = _channel_read(mem, channels[0])
        payload, tag = _tvalue_parts(raw)
        if tag != LUA_TFUNCTION or not _valid_ptr(payload):
            raise ValueError("debug: function expected")
        _is_c, count = _closure_fields(mem, offs, payload)
        return str(count)

    return _debug_run(mem, root, offs, body, 1, run)


def debug_upvalue(mem, root, offs, body):
    mode = body.get("mode")
    if mode not in ("get", "set"):
        raise ValueError("debug: invalid upvalue request")
    index = _debug_index(body, "debug: invalid upvalue index")

    def run(channels, vm, guard):
        raw = _channel_read(mem, channels[0])
        payload, tag = _tvalue_parts(raw)
        if tag != LUA_TFUNCTION or not _valid_ptr(payload):
            raise ValueError("debug.getupvalue: function expected")
        closure_addr = payload
        is_c, count = _closure_fields(mem, offs, closure_addr)
        if index < 1 or index > count:
            return "0"
        base_off = (
            offs.get("Closure.CUpvalues", 0x30)
            if is_c
            else offs.get("Closure.UpRefs", 0x20)
        )
        slot = closure_addr + base_off + (index - 1) * 16
        target, container = _upvalue_target(mem, offs, slot)
        if target == 0:
            return "0"
        if mode == "get":
            value = mem.readbytes(target, 16)
            if len(value) < 16:
                raise ValueError("debug.getupvalue: the value could not be read")
            _channel_write(mem, offs, guard, channels[1], value)
            return "1"
        source = _channel_read(mem, channels[1])
        if not mem.writebytes(target, source):
            raise ValueError("debug.setupvalue: the value could not be written")
        if not _barrier_upvalue(mem, offs, guard, closure_addr, container):
            raise ValueError("debug.setupvalue: the value could not be written")
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)


def debug_upvalues(mem, root, offs, body):
    def run(channels, vm, guard):
        raw = _channel_read(mem, channels[0])
        payload, tag = _tvalue_parts(raw)
        if tag != LUA_TFUNCTION or not _valid_ptr(payload):
            raise ValueError("debug.getupvalues: function expected")
        is_c, count = _closure_fields(mem, offs, payload)
        if is_c:
            raise ValueError("debug.getupvalues: C closures are not supported")
        if count <= 0:
            return "0"
        buffer_addr = channels[1]["table"]
        array = channels[1]["array"]
        size_raw = mem.readbytes(buffer_addr + offs.get("LuaTable.SizeArray", 0x8), 4)
        if len(size_raw) < 4:
            raise ValueError("debug.getupvalues: the buffer has no array part")
        capacity = struct.unpack("<i", size_raw)[0]
        if not _valid_ptr(array) or capacity <= 1:
            raise ValueError("debug.getupvalues: the buffer has no array part")
        limit = capacity - 1
        if limit > count:
            limit = count
        values = []
        base_off = offs.get("Closure.UpRefs", 0x20)
        for index in range(limit):
            slot = payload + base_off + index * 16
            target, _container = _upvalue_target(mem, offs, slot)
            if target == 0:
                break
            value = mem.readbytes(target, 16)
            if len(value) < 16:
                raise ValueError("debug.getupvalues: the value could not be read")
            values.append(value)
        written = len(values)
        if written > 0:
            if not mem.writebytes(array + 16, b"".join(values)):
                raise ValueError("debug.getupvalues: the values could not be copied")
            marked_off = offs.get("LuaObject.Marked", 0x2)
            if not _write_barrier(
                mem, offs, guard.global_state, buffer_addr, marked_off, guard.gcstate
            ):
                raise ValueError("debug.getupvalues: the values could not be copied")
        return str(written)

    return _debug_run(mem, root, offs, body, 2, run)


def debug_constants(mem, root, offs, body):
    def run(channels, vm, guard):
        raw = _channel_read(mem, channels[0])
        proto = _requested_proto(mem, offs, body)
        if proto is None:
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TFUNCTION or not _valid_ptr(payload):
                raise ValueError("debug.getconstants: function expected")
            proto = _closure_proto(mem, offs, payload)
        base, count = _proto_constants(mem, offs, proto)
        buffer_addr = channels[1]["table"]
        array = channels[1]["array"]
        size_raw = mem.readbytes(buffer_addr + offs.get("LuaTable.SizeArray", 0x8), 4)
        if len(size_raw) < 4:
            raise ValueError("debug.getconstants: the buffer has no array part")
        capacity = struct.unpack("<i", size_raw)[0]
        if not _valid_ptr(array) or capacity <= 1:
            raise ValueError("debug.getconstants: the buffer has no array part")
        limit = capacity - 1
        if limit > 256:
            limit = 256
        written = count if count < limit else limit
        if written > 0:
            blob = mem.readbytes(base, written * 16)
            if len(blob) < written * 16:
                raise ValueError("debug.getconstants: the constants could not be copied")
            filtered = b"".join(
                _constant_value(blob[position * 16:(position + 1) * 16])
                for position in range(written)
            )
            if not mem.writebytes(array + 16, filtered):
                raise ValueError("debug.getconstants: the constants could not be copied")
            marked_off = offs.get("LuaObject.Marked", 0x2)
            if not _write_barrier(
                mem, offs, guard.global_state, buffer_addr, marked_off, guard.gcstate
            ):
                raise ValueError("debug.getconstants: the constants could not be copied")
        return str(written)

    return _debug_run(mem, root, offs, body, 2, run)


def debug_constant(mem, root, offs, body):
    mode = body.get("mode")
    if mode not in ("get", "set"):
        raise ValueError("debug: invalid constant request")
    index = _debug_index(body, "debug.getconstant: invalid index")

    def run(channels, vm, guard):
        raw = _channel_read(mem, channels[0])
        proto = _requested_proto(mem, offs, body)
        if proto is None:
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TFUNCTION or not _valid_ptr(payload):
                raise ValueError("debug.getconstant: function expected")
            proto = _closure_proto(mem, offs, payload)
        base, count = _proto_constants(mem, offs, proto)
        if index < 1 or index > count:
            if mode == "get":
                raise ValueError("debug.getconstant: index out of range")
            raise ValueError("debug.setconstant: index out of range")
        slot = base + (index - 1) * 16
        if mode == "get":
            value = mem.readbytes(slot, 16)
            if len(value) < 16:
                raise ValueError("debug.getconstant: the constant could not be read")
            _channel_write(mem, offs, guard, channels[1], _constant_value(value))
            return "1"
        old = mem.readbytes(slot, 16)
        if len(old) < 16:
            raise ValueError("debug.setconstant: the constant could not be read")
        source = _channel_read(mem, channels[1])
        _old_payload, old_tag = _tvalue_parts(old)
        _new_payload, new_tag = _tvalue_parts(source)
        if (
            old_tag != new_tag
            or old_tag == LUA_TFUNCTION
            or old_tag == LUA_TTABLE
        ):
            raise ValueError("debug.setconstant: constant type must match")
        if not mem.writebytes(slot, source):
            raise ValueError("debug.setconstant: the constant could not be written")
        if not _gray_container(mem, offs, guard, proto):
            raise ValueError("debug.setconstant: the constant could not be written")
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)


def _iter_gc_objects(mem, global_state, offs, max_pages=4096):
    type_off = offs.get("GCObject.Type", 0x1)
    for header in _gcpages_for_global(mem, global_state, offs, max_pages=max_pages):
        if header["busy"] <= 0:
            continue
        block_size = header["block_size"]
        if block_size < 8:
            continue
        data = header["data"]
        length = header["count"] * block_size
        if length <= 0 or length > 0x800000:
            continue
        region = mem.readbytes(data, length)
        if len(region) < length:
            continue
        start = header["free_next"] + block_size
        if start < 0:
            start = 0
        if start >= len(region):
            continue
        end = len(region) - 8
        for offset in range(start, end + 1, block_size):
            if region[offset + type_off] == LUA_TNIL:
                continue
            yield data + offset, region, offset


def _collect_active_closures(mem, global_state, offs, proto, currentwhite, limit=256, gcstate=-1):
    is_c_off = offs.get("Closure.IsC", 0x3)
    preload_off = offs.get("Closure.Preload", 0x6)
    proto_off = offs.get("Closure.Proto", 0x18)
    marked_off = offs.get("LuaObject.Marked", 0x2)
    type_off = offs.get("GCObject.Type", 0x1)
    other = _dead_bits(currentwhite, gcstate)
    result = []
    for address, region, offset in _iter_gc_objects(mem, global_state, offs, 65536):
        if len(result) >= limit:
            break
        if offset + proto_off + 8 > len(region):
            continue
        if region[offset + type_off] != LUA_TFUNCTION:
            continue
        if (region[offset + marked_off] & 0x0B) == other:
            continue
        if region[offset + preload_off] != 0 or region[offset + is_c_off] != 0:
            continue
        if struct.unpack_from("<Q", region, offset + proto_off)[0] == proto:
            result.append(address)
    return result


def _write_functions_channel(mem, offs, guard, channel, addresses):
    buffer_addr = channel["table"]
    array = channel["array"]
    raw = mem.readbytes(buffer_addr + offs.get("LuaTable.SizeArray", 0x8), 4)
    if len(raw) < 4:
        raise ValueError("debug.getproto: the result buffer could not be read")
    capacity = struct.unpack("<i", raw)[0]
    if not _valid_ptr(array) or capacity <= 1:
        raise ValueError("debug.getproto: the result buffer has no array part")
    limit = len(addresses)
    if limit > capacity - 1:
        limit = capacity - 1
    if limit > 256:
        limit = 256
    if limit <= 0:
        return 0
    payload = b"".join(
        struct.pack("<Q", address) + b"\x00" * 4 + struct.pack("<i", LUA_TFUNCTION)
        for address in addresses[:limit]
    )
    if not mem.writebytes(array + 16, payload):
        raise ValueError("debug.getproto: the active prototypes could not be copied")
    marked_off = offs.get("LuaObject.Marked", 0x2)
    if not _write_barrier(
        mem, offs, guard.global_state, buffer_addr, marked_off, guard.gcstate
    ):
        raise ValueError("debug.getproto: the active prototypes could not be copied")
    return limit


def debug_proto(mem, root, offs, body):
    mode = body.get("mode")
    if mode not in (
        "proto_count",
        "proto_list",
        "proto_inactive",
        "proto_meta",
        "proto_one",
        "proto_active",
    ):
        raise ValueError("debug.getproto: unknown request " + str(mode))
    index = 0
    if mode in ("proto_one", "proto_inactive", "proto_active"):
        index = _debug_index(body, "debug.getproto: the prototype index is out of range")
    channel_count = 1 if mode == "proto_count" else 2

    def run(channels, vm, guard):
        proto = _target_proto(mem, offs, channels, body, "debug.getproto")
        children, count = _proto_children(mem, offs, proto)
        if mode == "proto_count":
            return str(count)

        def child_at(position):
            child = mem.readptr(children + position * 8)
            if not _valid_ptr(child):
                raise ValueError("debug.getproto: the prototype could not be read")
            return child

        if mode == "proto_meta":
            _write_meta_channel(
                mem, offs, guard, channels[1], [_proto_meta(mem, offs, proto)]
            )
            return "1"

        if mode == "proto_inactive":
            if index < 1 or index > count:
                raise ValueError("debug.getproto: the prototype index is out of range")
            _write_meta_channel(
                mem,
                offs,
                guard,
                channels[1],
                [_proto_meta(mem, offs, child_at(index - 1))],
            )
            return "1"

        if mode == "proto_active":
            if index < 1 or index > count:
                raise ValueError("debug.getproto: the prototype index is out of range")
            target = child_at(index - 1)
            addresses = _collect_active_closures(
                mem, guard.global_state, offs, target, guard.currentwhite, 256, guard.gcstate
            )
            return str(_write_functions_channel(mem, offs, guard, channels[1], addresses))

        if mode == "proto_list":
            metas = []
            for position in range(count):
                metas.append(_proto_meta(mem, offs, child_at(position)))
            _write_meta_channel(mem, offs, guard, channels[1], metas)
            return str(count)

        def attach(child, shell):
            if not _valid_ptr(shell):
                raise ValueError("debug.getproto: the shell is gone")
            required = mem.readbytes(child + offs.get("Proto.Nups", 0x6), 1)
            carried = mem.readbytes(shell + offs.get("Closure.NuPvalues", 0x5), 1)
            if len(required) < 1 or len(carried) < 1:
                raise ValueError("debug.getproto: the prototype could not be read")
            if required[0] > carried[0]:
                raise ValueError("debug.getproto: the prototype reads more upvalues than the shell carries")
            stack_need = mem.readbytes(child + offs.get("Proto.MaxStackSize", 0x3), 1)
            shell_stack = mem.readbytes(shell + offs.get("Closure.StackSize", 0x4), 1)
            if len(stack_need) < 1 or len(shell_stack) < 1:
                raise ValueError("debug.getproto: the prototype could not be read")
            if stack_need[0] > shell_stack[0]:
                if not mem.writeuint8(shell + offs.get("Closure.StackSize", 0x4), stack_need[0]):
                    raise ValueError("debug.getproto: the prototype could not be attached")
            if not mem.writeptr(shell + offs.get("Closure.Proto", 0x18), child):
                raise ValueError("debug.getproto: the prototype could not be attached")
            if not _gray_container(mem, offs, guard, shell):
                raise ValueError("debug.getproto: the prototype could not be attached")

        if index < 1 or index > count:
            raise ValueError("debug.getproto: the prototype index is out of range")
        shell_raw = _channel_read(mem, channels[1])
        shell_addr, shell_tag = _tvalue_parts(shell_raw)
        if shell_tag != LUA_TFUNCTION or not _valid_ptr(shell_addr):
            raise ValueError("debug.getproto: the shell is gone")
        attach(child_at(index - 1), shell_addr)
        return "1"

    return _debug_run(mem, root, offs, body, channel_count, run)


def debug_source(mem, root, offs, body):
    source_off = offs.get("Proto.Source", 0x8)

    def run(channels, vm, guard):
        raw = _channel_read(mem, channels[0], 2)
        name_raw = _channel_read(mem, channels[0], 3)
        payload, tag = _tvalue_parts(raw)
        if tag != LUA_TFUNCTION or not _valid_ptr(payload):
            raise ValueError("debug: function expected")
        name_ptr, name_tag = _tvalue_parts(name_raw)
        if name_tag != LUA_TSTRING or not _valid_ptr(name_ptr):
            raise ValueError("debug: chunk name expected")
        if not _string_pointer(mem, offs, name_ptr):
            raise ValueError("debug: chunk name expected")
        proto = _closure_proto(mem, offs, payload)
        pending = [proto]
        seen = set()
        written = 0
        while pending:
            current = pending.pop()
            if current in seen:
                continue
            seen.add(current)
            if len(seen) > 0x10000:
                raise ValueError("debug: too many prototypes")
            type_off = offs.get("GCObject.Type", 0x1)
            head = mem.readbytes(current + type_off, 1)
            if len(head) < 1 or head[0] != LUA_TPROTO:
                raise ValueError("debug: the prototype could not be read")
            if not mem.writeptr(current + source_off, name_ptr):
                raise ValueError("debug: the prototype source could not be written")
            if not _gray_container(mem, offs, guard, current):
                raise ValueError("debug: the prototype source could not be written")
            written += 1
            children, count = _proto_children(mem, offs, current)
            for position in range(count):
                child = mem.readptr(children + position * 8)
                if _valid_ptr(child):
                    pending.append(child)
        return str(written)

    return _debug_run(mem, root, offs, body, 1, run)


def debug_setinfo(mem, root, offs, body):
    def run(channels, vm, guard):
        proto = _requested_proto(mem, offs, body)
        closure = 0
        is_c = False
        if proto is None:
            raw = _channel_read(mem, channels[0], 2)
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TFUNCTION or not _valid_ptr(payload):
                raise ValueError("debug.setinfo: function expected")
            closure = payload
            is_c, _count = _closure_fields(mem, offs, closure)
            if not is_c:
                proto = _closure_proto(mem, offs, closure)
        want_name = body.get("name") is True
        want_source = body.get("source") is True
        name_ptr = 0
        source_ptr = 0
        if want_name:
            raw = _channel_read(mem, channels[0], 3)
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TSTRING or not _string_pointer(mem, offs, payload):
                raise ValueError("debug.setinfo: invalid type for 'name' (string expected)")
            name_ptr = payload
        if want_source:
            raw = _channel_read(mem, channels[0], 4)
            payload, tag = _tvalue_parts(raw)
            if tag != LUA_TSTRING or not _string_pointer(mem, offs, payload):
                raise ValueError("debug.setinfo: invalid type for 'source' (string expected)")
            source_ptr = payload
        linedefined = _debug_integer(
            body,
            "linedefined",
            "debug.setinfo: invalid type for 'linedefined' (number expected)",
            required=False,
        )
        if linedefined is not None and (
            linedefined < -0x80000000 or linedefined > 0x7FFFFFFF
        ):
            raise ValueError(
                "debug.setinfo: invalid type for 'linedefined' (number out of range)"
            )
        if is_c:
            if want_name:
                if not mem.writeptr(closure + offs.get("Closure.DebugName", 0x18), name_ptr):
                    raise ValueError(
                        "debug.setinfo: the function name could not be written"
                    )
                if not _gray_container(mem, offs, guard, closure):
                    raise ValueError(
                        "debug.setinfo: the function name could not be written"
                    )
            return "0"
        if not _valid_ptr(proto):
            raise ValueError("debug.setinfo: function expected")
        head = mem.readbytes(proto + offs.get("GCObject.Type", 0x1), 1)
        if len(head) < 1 or head[0] != LUA_TPROTO:
            raise ValueError("debug.setinfo: the prototype is no longer available")
        if want_name:
            field = proto + offs.get("Proto.DebugName", 0x48)
            if not mem.writeptr(field, name_ptr):
                raise ValueError("debug.setinfo: the function name could not be written")
        if want_source:
            field = proto + offs.get("Proto.Source", 0x8)
            if not mem.writeptr(field, source_ptr):
                raise ValueError(
                    "debug.setinfo: the function source could not be written"
                )
        if linedefined is not None:
            if not mem.writeint(proto + offs.get("Proto.LineDefined", 0xB0), linedefined):
                raise ValueError("debug.setinfo: the function line could not be written")
        if want_name or want_source:
            if not _gray_container(mem, offs, guard, proto):
                raise ValueError("debug.setinfo: the function info could not be written")
        return str(proto)

    return _debug_run(mem, root, offs, body, 1, run)


_RAWMT_SCHEMES = ("plain", "sub", "xor", "rsub", "add")


def _raw_object_type(mem, offs, addr):
    if not _valid_ptr(addr):
        return -1
    raw = mem.readbytes(addr + offs.get("GCObject.Type", 0x1), 1)
    if len(raw) < 1:
        return -1
    return raw[0]


def _raw_table_ptr(mem, offs, addr):
    return _raw_object_type(mem, offs, addr) == LUA_TTABLE


def _raw_decode_metatable(stored, field, scheme):
    if scheme == "sub":
        return (stored - field) & _MASK64
    if scheme == "plain":
        return stored & _MASK64
    if scheme == "xor":
        return (stored ^ field) & _MASK64
    if scheme == "rsub":
        return (field - stored) & _MASK64
    return (stored + field) & _MASK64


def _raw_encode_metatable(value, field, scheme):
    if scheme == "sub":
        return (value + field) & _MASK64
    if scheme == "plain":
        return value & _MASK64
    if scheme == "xor":
        return (value ^ field) & _MASK64
    if scheme == "rsub":
        return (field - value) & _MASK64
    return (value - field) & _MASK64


def _userdata_metatable(mem, offs, addr, context):
    field = addr + offs.get("Udata.Metatable", 0x8)
    raw = mem.readbytes(field, 8)
    if len(raw) < 8:
        raise ValueError(context + ": the instance could not be read")
    stored = struct.unpack("<Q", raw)[0]
    for scheme in _RAWMT_SCHEMES:
        decoded = _raw_decode_metatable(stored, field, scheme)
        if _raw_table_ptr(mem, offs, decoded):
            return decoded, scheme
    if stored == 0:
        return 0, "plain"
    return 0, "plain"


def _raw_get_metatable(mem, offs, guard, payload, tag):
    if tag == LUA_TTABLE:
        if not _raw_table_ptr(mem, offs, payload):
            return 0
        metatable = mem.readptr(payload + offs.get("LuaTable.Metatable", 0x28))
        return metatable if _raw_table_ptr(mem, offs, metatable) else 0
    if tag == LUA_TUSERDATA:
        if _raw_object_type(mem, offs, payload) != LUA_TUSERDATA:
            return 0
        metatable, _scheme = _userdata_metatable(mem, offs, payload, "getrawmetatable")
        return metatable
    if tag == LUA_TOBJECT:
        if _raw_object_type(mem, offs, payload) != LUA_TOBJECT:
            return 0
        lclass = mem.readptr(payload + offs.get("LuaObject.LClass", 0x10))
        if _raw_object_type(mem, offs, lclass) != LUA_TCLASS:
            return 0
        metatable = mem.readptr(lclass + offs.get("LuauClass.InstanceMetatable", 0x50))
        return metatable if _raw_table_ptr(mem, offs, metatable) else 0
    if tag < 0 or tag >= LUA_TAG_COUNT:
        return 0
    metatable = mem.readptr(
        guard.global_state + offs.get("GlobalState.Mt", 0x440) + tag * 8
    )
    return metatable if _raw_table_ptr(mem, offs, metatable) else 0


def _raw_metatable_barrier(mem, offs, guard, container, new_mt):
    if not _valid_ptr(container) or not _valid_ptr(new_mt):
        return True
    marked_off = offs.get("LuaObject.Marked", 0x2)
    container_raw = mem.readbytes(container + marked_off, 1)
    if len(container_raw) < 1:
        return False
    container_mark = container_raw[0]
    if not (container_mark & 0x04):
        return True
    metatable_raw = mem.readbytes(new_mt + marked_off, 1)
    if len(metatable_raw) < 1:
        return False
    metatable_mark = metatable_raw[0]
    if not (metatable_mark & 0x03):
        return True
    if guard.gcstate in (1, 2, 3):
        gray_off = offs.get("GlobalState.Gray", 0x10)
        gclist_off = offs.get("LuaTable.GcList", 0x20)
        head = mem.readptr(guard.global_state + gray_off)
        if not mem.writeptr(new_mt + gclist_off, head):
            return False
        if not mem.writeptr(guard.global_state + gray_off, new_mt):
            return False
        return mem.writeuint8(new_mt + marked_off, metatable_mark & 0xFC)
    return mem.writeuint8(
        container + marked_off,
        (container_mark & 0xF8) | (guard.currentwhite & 0x03),
    )


def rawmt_get(mem, root, offs, body):
    def run(channels, vm, guard):
        raw = _channel_read(mem, channels[0])
        payload, tag = _tvalue_parts(raw)
        metatable = _raw_get_metatable(mem, offs, guard, payload, tag)
        if not metatable:
            return "0"
        answer = (
            struct.pack("<Q", metatable)
            + b"\x00" * 4
            + struct.pack("<i", LUA_TTABLE)
        )
        _channel_write(mem, offs, guard, channels[1], answer)
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)


def rawmt_set(mem, root, offs, body):
    def run(channels, vm, guard):
        target_raw = _channel_read(mem, channels[0])
        metatable_raw = _channel_read(mem, channels[1])
        target_payload, target_tag = _tvalue_parts(target_raw)
        metatable_payload, metatable_tag = _tvalue_parts(metatable_raw)
        if target_tag == LUA_TNIL:
            raise ValueError(
                "invalid argument #1 to 'setrawmetatable' (object must not be nil)"
            )
        if metatable_tag == LUA_TNIL:
            new_mt = 0
        elif metatable_tag == LUA_TTABLE:
            if not _raw_table_ptr(mem, offs, metatable_payload):
                raise ValueError("table or nil expected")
            new_mt = metatable_payload
        else:
            raise ValueError("table or nil expected")
        if target_tag == LUA_TTABLE:
            if _raw_object_type(mem, offs, target_payload) != LUA_TTABLE:
                raise ValueError("setrawmetatable: the table could not be read")
            if not mem.writeptr(
                target_payload + offs.get("LuaTable.Metatable", 0x28), new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            if new_mt and not _raw_metatable_barrier(
                mem, offs, guard, target_payload, new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            return "1"
        if target_tag == LUA_TUSERDATA:
            if _raw_object_type(mem, offs, target_payload) != LUA_TUSERDATA:
                raise ValueError("setrawmetatable: the instance could not be read")
            _old, scheme = _userdata_metatable(mem, offs, target_payload, "setrawmetatable")
            field = target_payload + offs.get("Udata.Metatable", 0x8)
            stored = _raw_encode_metatable(new_mt, field, scheme)
            if not mem.writeptr(field, stored):
                raise ValueError("setrawmetatable: the metatable could not be written")
            if new_mt and not _raw_metatable_barrier(
                mem, offs, guard, target_payload, new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            return "1"
        if target_tag == LUA_TOBJECT:
            if _raw_object_type(mem, offs, target_payload) != LUA_TOBJECT:
                raise ValueError("setrawmetatable: the instance could not be read")
            lclass = mem.readptr(target_payload + offs.get("LuaObject.LClass", 0x10))
            if _raw_object_type(mem, offs, lclass) != LUA_TCLASS:
                raise ValueError("setrawmetatable: the instance could not be read")
            if not mem.writeptr(
                lclass + offs.get("LuauClass.InstanceMetatable", 0x50), new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            if new_mt and not _raw_metatable_barrier(
                mem, offs, guard, lclass, new_mt
            ):
                raise ValueError("setrawmetatable: the metatable could not be written")
            return "1"
        if target_tag < 0 or target_tag >= LUA_TAG_COUNT:
            raise ValueError("setrawmetatable: unsupported value type")
        if not mem.writeptr(
            guard.global_state
            + offs.get("GlobalState.Mt", 0x440)
            + target_tag * 8,
            new_mt,
        ):
            raise ValueError("setrawmetatable: the metatable could not be written")
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)


def _debug_integer(body, key, message, required=True):
    if key not in body or body[key] is None:
        if required:
            raise ValueError(message)
        return None
    value = body[key]
    if isinstance(value, bool):
        raise ValueError(message)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    raise ValueError(message)


def _frame_function(mem, offs, frame):
    slot = mem.readptr(frame + offs.get("CallInfo.Func", 0x10))
    if not _valid_ptr(slot):
        return 0, -1
    raw = mem.readbytes(slot, 16)
    if len(raw) < 16:
        return 0, -1
    return _tvalue_parts(raw)


def _is_lua_frame(mem, offs, frame):
    payload, tag = _frame_function(mem, offs, frame)
    if tag != LUA_TFUNCTION or not _valid_ptr(payload):
        return False
    raw = mem.readbytes(payload + offs.get("Closure.IsC", 0x3), 1)
    return len(raw) == 1 and raw[0] == 0


def _resolve_stack_frame(mem, offs, state, running_state, wrapper, level, context):
    frame_size = offs.get("CallInfo.Size", 0x30)
    ci = mem.readptr(state + offs.get("LuaState.Ci", 0x30))
    base_ci = mem.readptr(state + offs.get("LuaState.BaseCi", 0x50))
    end_ci = mem.readptr(state + offs.get("LuaState.EndCi", 0x48))
    if not _valid_ptr(ci):
        raise ValueError(context + ": the thread has no frame")
    if (
        not _valid_ptr(base_ci)
        or ci < base_ci
        or (ci - base_ci) % frame_size != 0
        or (_valid_ptr(end_ci) and ci > end_ci)
    ):
        raise ValueError(context + ": invalid stack frame bounds")
    depth = (ci - base_ci) // frame_size
    if state == running_state:
        if not _valid_ptr(wrapper):
            raise ValueError(context + ": the Lua stack frame could not be resolved")
        cursor = ci
        found = 0
        steps = 0
        while cursor >= base_ci and steps <= depth and steps < 0x10000:
            payload, tag = _frame_function(mem, offs, cursor)
            if tag == LUA_TFUNCTION and payload == wrapper:
                found = cursor
                break
            if cursor == base_ci:
                break
            cursor -= frame_size
            steps += 1
        if not found:
            raise ValueError(context + ": the Lua stack frame could not be resolved")
        wrapper_index = (found - base_ci) // frame_size
        if level < 1 or level > wrapper_index - 1:
            raise ValueError(context + ": invalid stack level")
        frame = found - level * frame_size
    else:
        if level < 0 or level > depth - 1:
            raise ValueError(context + ": invalid stack level")
        frame = ci - level * frame_size
    if not _is_lua_frame(mem, offs, frame):
        raise ValueError(context + ": Lua stack frame expected")
    base = mem.readptr(frame + offs.get("CallInfo.Base", 0x00))
    top = mem.readptr(frame + offs.get("CallInfo.Top", 0x18))
    stack = mem.readptr(state + offs.get("LuaState.Stack", 0x40))
    stack_last = mem.readptr(state + offs.get("LuaState.StackLast", 0x28))
    if (
        not _valid_ptr(base)
        or not _valid_ptr(top)
        or not _valid_ptr(stack)
        or not _valid_ptr(stack_last)
        or base < stack
        or top < base
        or top > stack_last
        or (top - base) % 16 != 0
    ):
        raise ValueError(context + ": invalid stack frame bounds")
    count = (top - base) // 16
    if count > 0x10000:
        raise ValueError(context + ": invalid stack frame bounds")
    return base, count


def debug_stack(mem, root, offs, body):
    mode = body.get("mode")
    if mode not in ("get", "set"):
        raise ValueError("debug.getstack: invalid stack index")
    context = "debug.getstack" if mode == "get" else "debug.setstack"
    level = _debug_integer(body, "level", context + ": invalid stack level")
    index = _debug_integer(body, "index", context + ": invalid stack index", required=False)
    if index is not None and index < 1:
        raise ValueError(context + ": invalid stack index")

    def run(channels, vm, guard):
        thread_raw = _channel_read(mem, channels[0], 2)
        wrapper_raw = _channel_read(mem, channels[0], 3)
        running_raw = _channel_read(mem, channels[0], 4)
        thread_payload, thread_tag = _tvalue_parts(thread_raw)
        wrapper_payload, wrapper_tag = _tvalue_parts(wrapper_raw)
        running_payload, running_tag = _tvalue_parts(running_raw)
        default_state = vm.get("mainthread", 0) or vm.get("lua_state", 0)
        if thread_tag == LUA_TTHREAD and _valid_ptr(thread_payload):
            state = thread_payload
        else:
            state = default_state
        if running_tag == LUA_TTHREAD and _valid_ptr(running_payload):
            running_state = running_payload
        else:
            running_state = default_state
        if not _valid_ptr(state):
            raise ValueError(context + ": the thread has no frame")
        thread_global = mem.readptr(state + offs.get("LuaState.Global", 0x18))
        running_global = mem.readptr(running_state + offs.get("LuaState.Global", 0x18))
        if (
            _valid_ptr(thread_global)
            and _valid_ptr(running_global)
            and thread_global != running_global
        ):
            raise ValueError(context + ": thread belongs to a different VM")
        wrapper = (
            wrapper_payload
            if wrapper_tag == LUA_TFUNCTION and _valid_ptr(wrapper_payload)
            else 0
        )
        base, count = _resolve_stack_frame(
            mem, offs, state, running_state, wrapper, level, context
        )
        if mode == "get":
            if index is not None:
                if index > count:
                    raise ValueError("debug.getstack: invalid stack index")
                value = mem.readbytes(base + (index - 1) * 16, 16)
                if len(value) < 16:
                    raise ValueError("debug.getstack: the value could not be read")
                _channel_write(mem, offs, guard, channels[1], value)
                return "1"
            capacity_raw = mem.readbytes(
                channels[1]["table"] + offs.get("LuaTable.SizeArray", 0x8), 4
            )
            if len(capacity_raw) < 4:
                raise ValueError("debug.getstack: the buffer has no array part")
            capacity = struct.unpack("<i", capacity_raw)[0]
            array = channels[1]["array"]
            if not _valid_ptr(array) or capacity <= 1:
                raise ValueError("debug.getstack: the buffer has no array part")
            if count > capacity - 1:
                raise ValueError("debug.getstack: the stack frame is too large")
            if count > 0:
                blob = mem.readbytes(base, count * 16)
                if len(blob) < count * 16 or not mem.writebytes(array + 16, blob):
                    raise ValueError("debug.getstack: the stack could not be copied")
                marked_off = offs.get("LuaObject.Marked", 0x2)
                if not _write_barrier(
                    mem,
                    offs,
                    guard.global_state,
                    channels[1]["table"],
                    marked_off,
                    guard.gcstate,
                ):
                    raise ValueError("debug.getstack: the stack could not be copied")
            return str(count)
        if index is None:
            raise ValueError("debug.setstack: invalid stack index")
        if index > count:
            raise ValueError("debug.setstack: invalid stack index")
        slot = base + (index - 1) * 16
        frame_size = offs.get("CallInfo.Size", 0x30)
        ci = mem.readptr(state + offs.get("LuaState.Ci", 0x30))
        base_ci = mem.readptr(state + offs.get("LuaState.BaseCi", 0x50))
        if _valid_ptr(ci) and _valid_ptr(base_ci) and ci >= base_ci:
            active = base_ci + frame_size
            steps = 0
            while active <= ci and steps < 0x10000:
                func_slot = mem.readptr(active + offs.get("CallInfo.Func", 0x10))
                if func_slot == slot:
                    raise ValueError(
                        "debug.setstack: cannot replace an active call frame function"
                    )
                active += frame_size
                steps += 1
        source = _channel_read(mem, channels[1])
        if not mem.writebytes(slot, source):
            raise ValueError("debug.setstack: the value could not be written")
        if not _gray_container(mem, offs, guard, state):
            raise ValueError("debug.setstack: the value could not be written")
        return "1"

    return _debug_run(mem, root, offs, body, 2, run)
