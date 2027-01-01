import os
import sys
import threading
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .update.offsets import clientversion, getoffsets
from .rbx.mem import memory
from .rbx.instance import instance
from .rbx.attach import attachment
from .execution import bytecode
from .execution.engine import carrier, ranstates, loadedstate, runningstate

processname = "sober"
homename = "LuaApp"

def soberlogsdirs():
    base = os.path.expanduser(os.path.join("~", ".var", "app", "org.vinegarhq.Sober", "data", "sober"))
    return [os.path.join(base, "appData", "logs"), os.path.join(base, "sober_logs")]

def soberlogsdir():
    return soberlogsdirs()[0]

def logdirectory():
    override = os.environ.get("SOBER_LOGS_DIR", "")
    if override:
        return override
    for candidate in soberlogsdirs():
        if os.path.isdir(candidate):
            return candidate
    return soberlogsdir()

pumprounds = 3
pumpwait = 0.35

reasonbusy = "carrier busy, reuse the listener instead"

markerprefix = "bi_mrk_"
corruptneedle = "Jest: bytecode corrupted"
failneedle = "Requested module experienced an error"

requirebypass = 0xB60

bigarenasize = 8000000
bigarenamarker = b"__BI_BIG_ARENA_9e41c7b2__"

listenerscript = """
local http = bi.rawgame:GetService("HttpService")
local coregui = bi.rawgame:GetService("CoreGui")

local serverurl = "http://127.0.0.1:SERVERPORT"
local generation = GENERATION

local holder = coregui:FindFirstChild("bihost")
if holder == nil then
	holder = Instance.new("Folder")
	holder.Name = "bihost"
	holder.Parent = coregui
end

local token = tostring(generation) .. "-" .. "SERVERPORT" .. "-" .. tostring(math.random(1000, 999999))

local beacon = holder:FindFirstChild("bigen")
if beacon == nil then
	beacon = Instance.new("StringValue")
	beacon.Name = "bigen"
	beacon.Parent = holder
end
beacon.Value = token

local alive = holder:FindFirstChild("bilive")
if alive == nil then
	alive = Instance.new("BoolValue")
	alive.Name = "bilive"
	alive.Parent = holder
end
alive.Value = true

local beat = holder:FindFirstChild("bibeat")
if beat == nil then
	beat = Instance.new("IntValue")
	beat.Name = "bibeat"
	beat.Parent = holder
end
beat.Value = 0

local function owns()
	local ok, mine = pcall(function()
		local host = coregui:FindFirstChild("bihost")
		if host == nil then
			return false
		end
		local mark = host:FindFirstChild("bigen")
		if mark == nil then
			return false
		end
		return mark.Value == token
	end)
	if not ok then
		return false
	end
	return mine == true
end

local slotnames = { "bslot1", "bslot2", "bslot3", "bslot4" }
local slots = {}
for index = 1, #slotnames do
	local found = holder:FindFirstChild(slotnames[index])
	if found == nil or found.ClassName ~= "ModuleScript" then
		if found ~= nil then
			pcall(function()
				found:Destroy()
			end)
		end
		found = Instance.new("ModuleScript")
		found.Name = slotnames[index]
		found.Parent = holder
	end
	slots[index] = found
end

local serial = 0
local retired = false
local failures = 0

local pendinglogs = {}
local loghead = 1
local logcount = 0
local loglimit = 600
local logconnection = nil

local function logkind(messageType)
	local ok, name = pcall(function()
		return messageType.Name
	end)
	if not ok then
		return "output"
	end
	if name == "MessageError" then
		return "error"
	elseif name == "MessageWarning" then
		return "warning"
	elseif name == "MessageInfo" then
		return "info"
	end
	return "output"
end

local function queuelog(message, messageType)
	if retired or not owns() then
		return
	end
	local text = tostring(message)
	if text == "" then
		return
	end
	if #text > 4000 then
		text = string.sub(text, 1, 4000) .. "..."
	end
	if logcount >= loglimit then
		pendinglogs[loghead] = nil
		loghead = (loghead % loglimit) + 1
		logcount -= 1
	end
	local tail = ((loghead + logcount - 1) % loglimit) + 1
	pendinglogs[tail] = { text = text, kind = logkind(messageType) }
	logcount += 1
end

pcall(function()
	local logservice = bi.rawgame:GetService("LogService")
	local okhist, history = pcall(function()
		return logservice:GetLogHistory()
	end)
	if okhist and type(history) == "table" then
		local first = math.max(1, #history - 249)
		for index = first, #history do
			local entry = history[index]
			if type(entry) == "table" and entry.message ~= nil then
				queuelog(entry.message, entry.messageType)
			end
		end
	end
	local okconnect, connection = pcall(function()
		return logservice.MessageOut:Connect(function(message, messageType)
			if retired or not owns() then
				if logconnection ~= nil then
					pcall(function()
						logconnection:Disconnect()
					end)
					logconnection = nil
				end
				return
			end
			queuelog(message, messageType)
		end)
	end)
	if okconnect then
		logconnection = connection
	end
end)

local function flushlogs()
	if logcount == 0 then
		return
	end
	local count = math.min(logcount, 100)
	local batch = table.create(count)
	for index = 1, count do
		batch[index] = pendinglogs[loghead]
		pendinglogs[loghead] = nil
		loghead = (loghead % loglimit) + 1
		logcount -= 1
	end
	local sent = pcall(bi.bridgePost, "consolelogs", { entries = batch }, 1.5)
	if not sent then
		local keepCount = math.min(logcount, loglimit - count)
		local kept = table.create(keepCount)
		for index = 1, keepCount do
			kept[index] = pendinglogs[loghead]
			loghead = (loghead % loglimit) + 1
		end
		local fresh = {}
		for index = 1, count do
			fresh[index] = batch[index]
		end
		for index = 1, keepCount do
			fresh[count + index] = kept[index]
		end
		pendinglogs = fresh
		loghead = 1
		logcount = count + keepCount
	end
end

task.spawn(function()
	while not retired and owns() do
		if logcount > 0 then
			pcall(flushlogs)
		end
		task.wait(0.15)
	end
	if logconnection ~= nil then
		pcall(function()
			logconnection:Disconnect()
		end)
		logconnection = nil
	end
end)

task.spawn(function()
	while not retired and owns() do
		if type(bi.rakpump) == "function" then
			pcall(bi.rakpump, generation)
		end
		task.wait(0.05)
	end
end)

task.spawn(function()
	while not retired and owns() do
		serial = serial + 1
		beat.Value = serial
		local index = ((serial - 1) % #slots) + 1
		local body, status = bi.httpPost("/ls?c=" .. slotnames[index] .. "&g=" .. tostring(generation), "", 5)
		if status == 409 then
			retired = true
		elseif status == 200 then
			failures = 0
			local ok, chunk = pcall(bi.rawrequire, bi.unwrap(slots[index]))
			if ok and type(chunk) == "function" then
				pcall(setfenv, chunk, getfenv(0))
				task.spawn(function()
					local ran, problem = pcall(chunk)
					if not ran then
						warn(tostring(problem))
					end
				end)
			elseif not ok then
				warn(tostring(chunk))
			end
		elseif type(status) ~= "number" or status == 0 then
			failures = failures + 1
			if failures >= 25 then
				retired = true
			else
				task.wait(0.1)
			end
		elseif status >= 500 then
			task.wait(0.1)
		else
			failures = 0
		end
	end
	if logconnection ~= nil then
		pcall(function()
			logconnection:Disconnect()
		end)
		logconnection = nil
	end
	if owns() then
		alive.Value = false
	end
end)
"""

bootstrapscript = """
local ok, made = pcall(function()
	local cg = game:GetService("CoreGui")
	local out = {}
	for i = 1, 5 do
		local name = "bibootbuf" .. i
		local h = cg:FindFirstChild(name)
		local keep = false
		if h ~= nil and h.ClassName == "StringValue" then
			keep = #h.Value >= 100000
		end
		if not keep then
			if h ~= nil then pcall(function() h:Destroy() end) end
			h = Instance.new("StringValue")
			h.Name = name
			h.Value = string.rep("A", 190000)
			h.Parent = cg
		end
		out[i] = h
	end
	return out
end)
pcall(function()
	if type(shared) == "table" then
		local marker = "__BI_BIG_ARENA_9e41c7b2__"
		local size = 8000000
		local cached = shared.__bi_big_arena
		if type(cached) ~= "string" or #cached ~= size or string.sub(cached, 1, #marker) ~= marker then
			shared.__bi_big_arena = marker .. string.rep("A", size - #marker)
		end
	end
end)
local function stubhide() end
local function stubmodal() return false end
return { HideTemp = stubhide, GetIsModal = stubmodal }
"""

class runtime:
    def __init__(self, root=None):
        self.base = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.logs = logdirectory()
        self.error = ""
        self.runner = None
        self.probe = None
        self.bypass = None
        self.previous = None
        self.mem_holder = None
        self.arena = None
        self.arenapid = 0
        self._inject_lock = threading.Lock()
        self._watch_lock = threading.Lock()
        self._watch_stop = threading.Event()
        self._watch_thread = None
        self._last_dm = 0
        self._injected_dm = 0
        self._state = "idle"
        try:
            from .update import downloads
            downloads.bootstrap()
        except Exception:
            pass

    def markerpath(self):
        return os.path.join(self.base, "src", "environment", "utils", "marker.luau")

    def environmentdir(self):
        return os.path.join(self.base, "src", "environment")

    def loadmarker(self, tag):
        target = self.markerpath()
        if not os.path.isfile(target):
            return ""
        with open(target, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        return text.replace("TAGVALUE", '"' + tag + '"')

    def readluau(self, target):
        if not os.path.isfile(target):
            return ""
        with open(target, "r", encoding="utf-8-sig", errors="replace") as handle:
            text = handle.read()
        depth = 0
        kept = []
        for line in text.splitlines():
            stripped = line.strip()
            if stripped == "return exported" and depth == 0:
                continue
            kept.append(line)
            depth += stripped.count("function")
            depth -= stripped.count("end")
            if depth < 0:
                depth = 0
        return "\n".join(kept)

    def collect(self, folder):
        target = os.path.join(self.environmentdir(), folder)
        if not os.path.isdir(target):
            return []
        names = sorted(
            name for name in os.listdir(target)
            if name.endswith(".luau") and name != "marker.luau"
        )
        return [os.path.join(target, name) for name in names]

    def environmentfiles(self):
        root = self.environmentdir()
        ordered = [os.path.join(root, "loader.luau")]
        ordered.extend(self.collect("utils"))
        ordered.extend(self.collect("modules"))
        return [path for path in ordered if os.path.isfile(path)]

    def epilogue(self):
        return (
            "\nbi.gameenv = bi.buildgameenv()\n\nbi.finish()\n"
            "\nassert(type(bi.installgameproxy) == \"function\", \"Security proxy installer missing\")\n"
            "assert(bi.installgameproxy() ~= nil, \"Security proxy installation failed\")\n"
        )

    def loadenvironment(self, portnumber=None):
        if not os.path.isfile(os.path.join(self.environmentdir(), "loader.luau")):
            return ""
        from . import bridge

        portvalue = str(portnumber or bridge.port)
        parts = []
        for path in self.environmentfiles():
            text = self.readluau(path)
            if text.strip():
                part = text.replace("BRIDGEPORT", portvalue)
                if path.endswith("loader.luau"):
                    parts.append(part)
                else:
                    parts.append("do\n" + part + "\nend")
        parts.append(self.epilogue())
        return "\n".join(parts)

    def newestlog(self):
        override = os.environ.get("SOBER_LOGS_DIR", "")
        folders = [override] if override else soberlogsdirs()
        newest = None
        best = 0
        for folder in folders:
            if not folder or not os.path.isdir(folder):
                continue
            for entry in os.listdir(folder):
                if not entry.endswith(".log"):
                    continue
                path = os.path.join(folder, entry)
                try:
                    stamp = os.path.getmtime(path)
                except OSError:
                    continue
                if stamp > best:
                    best = stamp
                    newest = path
        return newest

    def count(self, path, needle):
        if not path:
            return 0
        total = 0
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if needle in line:
                    total += 1
        return total

    def findmarkers(self, root, tag):
        wanted = markerprefix + tag
        for hostname in ("CoreGui", "Workspace"):
            host = root.findchild(hostname)
            if not host or not host.addr:
                continue
            for child in host.children():
                if child.name() == wanted:
                    return True
        return False

    def completionflag(self, root):
        value_off = getoffsets().get("Misc.Value")
        for hostname in ("CoreGui", "Workspace"):
            host = root.findchild(hostname)
            if not host or not host.addr:
                continue
            for child in host.children():
                if child.name() == "zzuncflag":
                    if not self.mem_holder:
                        return ""
                    return self.mem_holder.readstring(child.addr + value_off)
        return None

    def awaitcompletion(self, root, deadline=300.0):
        holder = getattr(self, "mem_holder", None)
        if holder is None:
            return False
        start = time.time()
        while time.time() - start < deadline:
            value = self.completionflag(root)
            if value is None:
                return False
            if value.startswith("done"):
                return True
            time.sleep(0.25)
        return False

    def findscriptcontext(self, root):
        for child in root.children():
            name = child.name()
            if name and name.replace(" ", "").lower() == "scriptcontext":
                return child
        return None

    def processpresent(self):
        return memory().findprocessid(processname)

    def connect(self):
        probe = memory()
        pid = probe.findprocessid(processname)
        if not pid:
            return (None, "roblox is not running")
        if not probe.attach(processname, writable=True):
            return (None, "could not open roblox: " + (probe.error or "unknown error"))
        return (probe, "")

    def quiescelistener(self):
        probe = self.probe
        if probe is None or not probe.valid() or self.runner is None:
            return False
        root = self.runner.root
        if not root or not root.addr:
            return False
        coregui = root.findchild("CoreGui")
        if not coregui or not coregui.addr:
            return False
        host = coregui.findchild("bihost")
        if not host or not host.addr:
            return False
        marker = host.findchild("bigen")
        if not marker or not marker.addr:
            return False
        valueoffset = self.runner.offs.get("Misc.Value", 160)
        header = probe.readbytes(marker.addr + valueoffset, 24)
        if len(header) != 24:
            return False
        if not probe.writebytes(marker.addr + valueoffset, b"\x00" * 24):
            return False
        time.sleep(0.4)
        return True

    def buffernodes(self, root):
        if not root or not root.addr:
            return []
        coregui = root.findchild("CoreGui")
        if not coregui or not coregui.addr:
            return []
        found = []
        for child in coregui.children():
            name = child.name()
            if name and name.startswith("bibootbuf"):
                found.append((name, child))
        found.sort(key=lambda item: item[0])
        return [node for _, node in found]

    def ensurebuffer(self):
        from .rbx import mem as memmod

        probe = self.probe
        if probe is None or not probe.valid() or self.runner is None:
            return (False, "the bridge probe is not attached")
        root = self.runner.root
        offs = self.runner.offs
        valueoffset = offs.get("Misc.Value", 160)
        if self.arena is not None and self.arenapid == probe.pid:
            nodes = self.buffernodes(root)
            if nodes:
                header = probe.readbytes(nodes[0].addr + valueoffset, 24)
                if len(header) == 24 and header[0] & 1:
                    pointer = int.from_bytes(header[16:24], "little")
                    if self.arena.covers(pointer):
                        probe.fallback = self.arena
                        if self.runner.mem is not None and self.runner.mem is not probe:
                            self.runner.mem.fallback = self.arena
                        return (True, {"reused": True, "segments": len(self.arena.segments), "size": self.arena.size})
        raw = bytecode.compile(bootstrapscript, 1, 1)
        if not raw:
            return (False, "bootstrap compile failed: " + (bytecode.error or "unknown"))
        blob = bytecode.buildblob(raw)
        if not blob:
            return (False, "bootstrap signing failed")
        engine = carrier(probe, offs, root)
        report = engine.swapinplace(blob)
        if not report.get("ok"):
            return (False, "bootstrap did not run: " + str(report.get("reason")))
        time.sleep(0.7)
        nodes = []
        for _ in range(40):
            nodes = self.buffernodes(root)
            if nodes:
                break
            time.sleep(0.05)
        if not nodes:
            return (False, "bootstrap buffer was not created")
        time.sleep(0.1)
        nodes = self.buffernodes(root)
        arena = memmod.externalarena()
        for node in nodes:
            header = probe.readbytes(node.addr + valueoffset, 24)
            if len(header) < 24 or not (header[0] & 1):
                continue
            size = int.from_bytes(header[8:16], "little")
            pointer = int.from_bytes(header[16:24], "little")
            if not pointer or size < 100000:
                continue
            if len(probe.readbytes(pointer, 8)) != 8:
                continue
            arena.addsegment(pointer, size, skip=0x8000)
        bigaddress = self.findbigarena(probe, arena)
        if bigaddress:
            arena.addsegment(bigaddress, bigarenasize)
        if not arena.segments or arena.size < 100000:
            return (False, "bootstrap buffer is unusable")
        probe.fallback = arena
        if self.runner.mem is not None and self.runner.mem is not probe:
            self.runner.mem.fallback = arena
        self.arena = arena
        self.arenapid = probe.pid
        return (True, {"reused": False, "segments": len(arena.segments), "size": arena.size, "buffers": len(nodes)})

    def findbigarena(self, probe, segments):
        pid = getattr(probe, "pid", 0)
        if not pid:
            return 0
        regions = []
        try:
            with open("/proc/%d/maps" % pid, "r", encoding="utf-8") as handle:
                for line in handle:
                    parts = line.split()
                    if len(parts) < 2 or "r" not in parts[1]:
                        continue
                    try:
                        start, end = (int(piece, 16) for piece in parts[0].split("-", 1))
                    except ValueError:
                        continue
                    path = parts[-1] if len(parts) >= 6 else ""
                    regions.append((start, end, path))
        except OSError:
            return 0
        marker = bigarenamarker
        overlap = len(marker) - 1

        def scan(start, end):
            cursor = start
            carry = b""
            while cursor < end:
                count = min(1024 * 1024, end - cursor)
                data = probe.readbytes(cursor, count)
                if not data:
                    break
                block = carry + data
                offset = 0
                while True:
                    index = block.find(marker, offset)
                    if index < 0:
                        break
                    address = cursor - len(carry) + index
                    if probe.readbytes(address + len(marker), 64) == b"A" * 64:
                        if len(probe.readbytes(address + bigarenasize - 1, 1)) == 1:
                            return address
                    offset = index + 1
                carry = block[-overlap:] if overlap else b""
                cursor += len(data)
            return 0

        preferred = set()
        for start, end, cursor in getattr(segments, "segments", []):
            for index, (low, high, path) in enumerate(regions):
                if low <= start < high:
                    preferred.add(index)
                    break
        for index in sorted(preferred):
            low, high, path = regions[index]
            address = scan(low, high)
            if address:
                return address
        for index, (low, high, path) in enumerate(regions):
            if index in preferred or path:
                continue
            if high - low < bigarenasize or high - low > 2 * 1024 * 1024 * 1024:
                continue
            address = scan(low, high)
            if address:
                return address
        return 0

    def loaded(self, probe, offs, root):
        flagoffset = offs.get("DataModel.GameLoaded")
        if flagoffset:
            flag = probe.readbytes(root.addr + flagoffset, 1)
            if flag and flag != b"\x00":
                return True
        return bool(root.findchild("Players")) and bool(root.findchild("Workspace"))

    def datamodelinfo(self, probe, offs=None):
        offs = offs or getoffsets()
        layer = attachment(offs)
        layer.mem = probe
        address = layer.resolvedatamodel()
        if not address:
            return (0, None, 0, False)
        root = instance(probe, offs, address)
        place_off = offs.get("DataModel.PlaceId")
        if place_off:
            place_id = layer.placeid(address)
            in_menu = place_id == 0
        else:
            place_id = 0
            in_menu = (root.name() == homename)
        return (address, root, place_id, in_menu)

    def datamodelready(self, probe, offs, root):
        if not root or not root.addr:
            return False
        if not self.loaded(probe, offs, root):
            return False
        if not self.findscriptcontext(root):
            return False
        if not root.findchild("CoreGui"):
            return False
        players = root.findchild("Players")
        if not players or not players.childcount():
            return False
        return True

    def attached(self):
        if self.runner is None or not getattr(self.runner, "running", False):
            return False
        if self.probe is None or not self.probe.valid():
            return False
        base = getattr(self.probe, "base", 0) or 0
        if base and not self.probe.readbytes(base, 2):
            return False
        if self._state in ("menu", "loading", "teleporting"):
            return True
        return bool(self.runner.holderaddr())

    def attachroot(self, probe):
        offs = getoffsets()
        address, root, _, in_menu = self.datamodelinfo(probe, offs)
        if not address or root is None:
            return (None, 0, "Roblox isn't ready yet. Wait a moment and try again.")
        if in_menu:
            return (None, 0, "You're still on the Roblox home screen. Join a game first.")
        if not self.loaded(probe, offs, root):
            return (None, 0, "The game is still loading. Wait until you can see the world, then try again.")
        return (root, offs, "")

    def enablebypass(self, probe, root, value=1):
        context = self.findscriptcontext(root)
        if not context or not context.addr:
            return (None, None)
        bypass_off = getoffsets().get("ScriptContext.RequireBypass", requirebypass)
        address = context.addr + bypass_off
        previous = probe.readuint8(address)
        probe.writeuint8(address, value)
        return (address, previous)

    def fire(self, source, tag, show=True, opentab=False):
        reused_handle = False
        if self.runner is not None and getattr(self.runner, "running", False) and self.runner.usable():
            probe = self.runner.mem
            root = self.runner.root
            offs = self.runner.offs
            reused_handle = True
        else:
            probe, problem = self.connect()
            if probe is None:
                return (False, problem)
            root, offs, problem = self.attachroot(probe)
            if root is None:
                probe.detach()
                return (False, problem)
        self.mem_holder = probe
        try:
            if self.arena is not None and self.arenapid == probe.pid:
                probe.fallback = self.arena

            engine = carrier(probe, offs, root)
            recovered = engine.recover()
            if not recovered["ok"]:
                return (False, "carrier is armed from a previous run and could not be restored: " + recovered["reason"])
            health = engine.healthcheck()
            if not health["ok"]:
                return (False, self.explain(health))

            raw = bytecode.compile(source, 1, 1)
            if not raw:
                return (False, "compile failed: " + (bytecode.error or ""))
            valid, reason = bytecode.verify_bytecode(raw)
            if not valid:
                return (False, "invalid bytecode: " + reason)
            blob = bytecode.buildblob(raw)
            if not blob:
                return (False, "signing failed: " + (bytecode.error or ""))

            logpath = self.newestlog()
            before = self.count(logpath, failneedle)
            beforecorrupt = self.count(logpath, corruptneedle)

            state = 0
            fired = False
            failure = ""
            restored = False
            restorereason = ""
            try:
                shot = engine.fire(blob, opentab=opentab)
                if not shot["ok"]:
                    failure = shot["reason"]
                else:
                    fired = True
                    engine.pump(rounds=pumprounds, wait=pumpwait)
                    state = engine.state()
                    if state in ranstates and "zzuncflag" in source:
                        self.awaitcompletion(root)
            except Exception as issue:
                failure = "engine raised " + type(issue).__name__ + ": " + str(issue)
            finally:
                try:
                    report = engine.restore()
                    restored = report["ok"]
                    restorereason = report["reason"]
                except Exception as issue:
                    restored = False
                    restorereason = "restore raised " + type(issue).__name__ + ": " + str(issue)
                try:
                    engine.closeui()
                except Exception:
                    pass

            if not fired:
                if not restored and restorereason:
                    return (False, failure + " and restore reported: " + restorereason)
                return (False, failure)

            if not restored:
                return (False, "carrier could not be put back after firing: " + restorereason)

            hit = bool(self.findmarkers(root, tag))
            after = self.count(logpath, failneedle)
            aftercorrupt = self.count(logpath, corruptneedle)

            detail = {
                "state": state,
                "restored": restored,
                "marker": hit,
                "corruption": aftercorrupt - beforecorrupt,
                "failures": after - before,
                "size": len(blob),
                "via": "carrier",
            }

            if show:
                print("state      ", hex(state))
                print("restored   ", restored)
                if restorereason:
                    print("restore say", restorereason)
                print("marker     ", "found" if hit else "missing")
                print("corruption ", detail["corruption"])
                print("failures   ", detail["failures"])
                print("payload    ", detail["size"])

            if hit:
                return (True, detail)
            if state in (loadedstate, runningstate, 0x3):
                return (True, detail)
            return (False, "the carrier fired but the script did not run")

        finally:
            self.mem_holder = None
            if not reused_handle:
                probe.detach()

    def explain(self, health):
        state = health.get("state", 0)
        length = health.get("length", 0)
        reason = health.get("reason", "") or ""
        if "not found" in reason:
            return "the carrier module could not be located in this client (Jest is gone or already burned), reuse the listener instead"
        if state not in (0, 0xFFFFFFFF00000003, 0xFFFFFFFF00000002, 0x102, 0x3, 0x2):
            return "carrier busy in state " + hex(state) + ", reuse the listener instead"
        if length <= 0 or length > 65536:
            return "carrier bytecode container is unusable (length " + str(length) + "), reuse the listener instead"
        return reason or reasonbusy

    def run(self, source, show=True):
        if not self.runviaexists():
            if self._state in ("menu", "loading", "teleporting"):
                return (False, "Roblox is in the menu or loading a game. Wait until you are in-game.")
            return (False, "Not attached. Click Attach first.")
        return self.runvialistener(source, show=show)

    def runviaexists(self):
        from . import bridge

        runner = bridge.listener.get("runner")
        if runner is None or not bridge.listener.get("active"):
            return False
        if not getattr(runner, "running", False):
            return False
        if not runner.usable():
            return False
        return bool(runner.holderaddr())

    def runvialistener(self, source, show=False):
        from . import bridge

        ticket = bridge.queue.offer(source)
        if not ticket.done.wait(6.0):
            return (False, "the listener is busy, try again")
        if not ticket.ok:
            return (False, ticket.message or "the listener could not run the script")
        if show:
            print("via        listener")
            print("queued     " + str(len(source)) + " bytes")
        return (True, {
            "via": "listener",
            "queued": len(source),
            "marker": True,
            "restored": True,
            "corruption": 0,
            "failures": 0,
            "size": len(source),
        })

    def _inject_into(self, root, portnumber, show=False, force=False):
        with self._inject_lock:
            if not force and self._injected_dm == root.addr and self.existinglistener(show=False):
                return (True, {"generation": 0, "reused": True})
            self.quiescelistener()
            ready, bufferinfo = self.ensurebuffer()
            if not ready:
                return (False, "memory buffer setup failed: " + str(bufferinfo))
            environment = self.loadenvironment(portnumber)
            if not environment:
                return (False, "A required BetterIncognito file is missing. Verify the installation and try again.")
            tag = "%d" % int(time.time() * 1000)
            marker = self.loadmarker(tag)
            if not marker:
                return (False, "A required BetterIncognito file is missing. Verify the installation and try again.")

            from . import bridge as bridgemod

            bridgemod.listener["generation"] = bridgemod.listener.get("generation", 0) + 1
            generation = bridgemod.listener["generation"]
            boot = listenerscript.replace("SERVERPORT", str(portnumber))
            boot = boot.replace("GENERATION", str(generation))

            payload = environment + "\n" + marker + "\ndo\n" + boot + "\nend\n"
            payload += "\nlocal function bi_stub_hide() end\nlocal function bi_stub_modal() return false end\nreturn {HideTemp=bi_stub_hide, GetIsModal=bi_stub_modal}\n"
            ok, detail = self.fire(payload, tag, show, opentab=True)
            if not ok:
                return (False, detail)

            bridgemod.listener["active"] = True
            bridgemod.listener["port"] = portnumber
            self._injected_dm = root.addr
            self._state = "ready"
            try:
                from .rbx import hooks as hookmod
                runner0 = getattr(self, "runner", None)
                if runner0 is not None:
                    if getattr(runner0, "mem", None) is not None:
                        bridgemod.listener["runner"] = runner0
                    hookmod.start(runner0.mem, runner0.root, runner0.offs)
            except Exception:
                pass

            for queued in bridgemod.drain_teleport_queue():
                self.runvialistener(queued, show=False)

            return (True, {"generation": generation, "detail": detail})

    def _start_watchdog(self):
        with self._watch_lock:
            if self._watch_thread is not None and self._watch_thread.is_alive():
                return
            self._watch_stop.clear()
            self._watch_thread = threading.Thread(target=self._watch_loop, daemon=True)
            self._watch_thread.start()

    def _stop_watchdog(self):
        self._watch_stop.set()
        thread = self._watch_thread
        if thread is not None and thread is not threading.current_thread() and thread.is_alive():
            thread.join(timeout=1.0)
        self._watch_thread = None

    def _watch_loop(self):
        from . import bridge as bridgemod

        while not self._watch_stop.is_set():
            probe = self.probe
            runner = self.runner
            if probe is None or runner is None or not getattr(runner, "running", False):
                break
            base = getattr(probe, "base", 0) or 0
            if not probe.valid() or (base and not probe.readbytes(base, 2)):
                self.stopbridge()
                break

            offs = runner.offs or getoffsets()
            dm_addr, candidate, _, in_menu = self.datamodelinfo(probe, offs)

            if dm_addr != self._last_dm:
                bridgemod.listener["generation"] = bridgemod.listener.get("generation", 0) + 1
                bridgemod.listener["active"] = False
                bridgemod.queue.flush("Teleporting to a new server...")
                self.bypass = None
                self.previous = None
                self._injected_dm = 0
                oldservice = runner.service
                if oldservice is not None:
                    try:
                        oldservice.stop()
                    except Exception:
                        pass
                runner.root = None
                runner.service = None
                self._last_dm = dm_addr
                if dm_addr and not in_menu:
                    self._state = "teleporting"

            if not dm_addr or in_menu:
                self._state = "menu"
                self._watch_stop.wait(0.2)
                continue

            if self._injected_dm == dm_addr and self.existinglistener(show=False):
                self._state = "ready"
                self._watch_stop.wait(0.2)
                continue

            if not self.datamodelready(probe, offs, candidate):
                self._state = "loading"
                self._watch_stop.wait(0.2)
                continue

            self._state = "loading"
            if self._watch_stop.wait(0.35):
                break

            latest_addr, latest_root, _, latest_menu = self.datamodelinfo(probe, offs)
            if latest_addr != dm_addr or latest_menu or not self.datamodelready(probe, offs, latest_root):
                continue

            runner.root = latest_root
            runner.startservice()
            self.bypass, self.previous = self.enablebypass(probe, latest_root)
            ok, _ = self._inject_into(latest_root, bridgemod.port, show=False)
            if not ok:
                self._watch_stop.wait(0.5)
                continue

            self._watch_stop.wait(0.2)

    def inject(self, show=True, force=False):
        if self.runner is not None and not getattr(self.runner, "running", False):
            self.runner = None
            self.probe = None
            self.bypass = None
            self.previous = None
        bridgeok, bridgereport = self.startbridge()
        if not bridgeok:
            return (False, str(bridgereport) or "Couldn't start the local bridge. Restart Roblox and try again.")

        if self._state in ("menu", "loading", "teleporting"):
            if show:
                print("bridge     ", "listening on 127.0.0.1:%d" % bridgereport["port"])
                print("listener   ", "waiting for a game (%s)" % self._state)
            return (True, {
                "pool": True,
                "poolreport": "",
                "bridge": True,
                "bridgereport": bridgereport,
                "listener": False,
                "listenerreport": "",
                "reused": False,
                "waiting": True,
                "in_menu": self._state == "menu",
            })

        existing = False if force else self.existinglistener(show=False)
        if existing:
            started, startreport = self.pokelistener(bridgereport["port"], show=False)
            report = {
                "pool": True,
                "poolreport": "",
                "bridge": True,
                "bridgereport": bridgereport,
                "listener": started,
                "listenerreport": startreport if not started else "",
                "reused": True,
            }
            if show:
                print("bridge     ", "listening on 127.0.0.1:%d" % bridgereport["port"])
                print("listener   ", "reused" if started else "failed: " + str(startreport))
            return (True, report)

        if self.runner is None or self.runner.root is None:
            return (False, "Roblox isn't ready yet. Wait a moment and try again.")

        ok, result = self._inject_into(self.runner.root, bridgereport["port"], show=show, force=force)
        if not ok:
            return (False, result)

        generation = result["generation"]
        report = {
            "pool": True,
            "poolreport": "",
            "bridge": True,
            "bridgereport": bridgereport,
            "listener": True,
            "listenerreport": "",
            "reused": False,
            "generation": generation,
        }
        if show:
            print("bridge     ", "listening on 127.0.0.1:%d" % bridgereport["port"])
            print("workspace  ", bridgereport.get("workspace", ""))
            print("listener   ", "running (generation %d)" % generation)
        return (True, report)

    def existinglistener(self, show=False):
        from . import bridge

        runner = bridge.listener.get("runner")
        if runner is None:
            return False
        if not runner.usable():
            return False
        node = runner.holder()
        if node is None or not getattr(node, "addr", 0):
            return False
        alive = node.findchild("bilive")
        if alive is None or not alive.addr:
            return False
        generation = bridge.listener.get("generation", 0)
        if generation <= 0:
            return False
        mark = node.findchild("bigen")
        if mark is None or not mark.addr:
            return False
        value_off = (runner.offs or getoffsets()).get("Misc.Value")
        current = runner.mem.readstring(mark.addr + value_off)
        if not current or not current.startswith(f"{generation}-{bridge.port}-"):
            return False
        return bool(runner.mem.readuint8(alive.addr + value_off))

    def pokelistener(self, portnumber, show=False):
        from . import bridge

        bridge.listener["active"] = True
        bridge.listener["port"] = portnumber
        if show:
            print("listener   ", "reusing the running loop on 127.0.0.1:%d" % portnumber)
        return (True, {"port": portnumber, "reused": True})

    def startbridge(self):
        from . import bridge

        offs = getoffsets()
        for event in ("MouseClick", "RightMouseClick", "MouseHoverEnter", "MouseHoverLeave"):
            name = "Fire" + event
            if offs.get("ClickDetector." + name) <= 0:
                return (False, f"missing ClickDetector.{name} for {clientversion}")
        if offs.get("ProximityPrompt.Fire") <= 0:
            return (False, f"missing ProximityPrompt.Fire for {clientversion}")
        if offs.get("Instance.Primitive") <= 0 or offs.get("Instance.PrimitiveWorld") <= 0:
            return (False, f"missing Instance physics offsets for {clientversion}")
        if offs.get("Instance.TouchHandler") <= 0:
            return (False, f"missing Instance.TouchHandler for {clientversion}")

        if self.runner is not None:
            runner_pid = getattr(getattr(self.runner, "mem", None), "pid", 0)
            probe_pid = getattr(getattr(self, "probe", None), "pid", 0)
            if not getattr(self.runner, "running", False) or (probe_pid and runner_pid != probe_pid):
                try:
                    self.runner.stop()
                except Exception:
                    pass
                self.runner = None
                self.probe = None
                self.bypass = None
                self.previous = None
        if self.runner is not None and self.runner.running:
            bridge.listener["runner"] = self.runner
            return (True, {"already": True, "port": bridge.port, "workspace": bridge.vault.root})

        probe, problem = self.connect()
        if probe is None:
            return (False, problem)
        offs = getoffsets()
        dm_addr, root, _, in_menu = self.datamodelinfo(probe, offs)
        if not dm_addr or root is None:
            probe.detach()
            return (False, "Roblox isn't ready yet. Wait a moment and try again.")

        ready_game = (not in_menu) and self.datamodelready(probe, offs, root)
        address, previous = (self.enablebypass(probe, root) if ready_game else (None, None))
        runner = bridge.bridge(probe, root if ready_game else None, offs)
        listened, served = runner.start()
        if not served and ready_game:
            runner.stop()
            probe.detach()
            return (False, "Couldn't start the local bridge. Restart Roblox and try again.")
        if not listened:
            runner.stop()
            probe.detach()
            return (False, runner.error or "Couldn't start the local bridge. Restart Roblox and try again.")

        self.runner = runner
        self.probe = probe
        self.bypass = address
        self.previous = previous
        self._last_dm = dm_addr
        self._injected_dm = 0
        self._state = "menu" if in_menu else ("ready" if ready_game else "loading")
        self._start_watchdog()
        return (True, {
            "port": bridge.port,
            "listening": listened,
            "service": served,
            "workspace": bridge.vault.root,
        })

    def stopbridge(self):
        self._stop_watchdog()
        self._last_dm = 0
        self._injected_dm = 0
        self._state = "idle"
        if self.runner is not None:
            self.runner.stop()
            self.runner = None
        if self.bypass is not None and self.previous is not None and self.probe is not None:
            try:
                self.probe.writeuint8(self.bypass, self.previous)
            except Exception:
                pass
        if self.probe is not None:
            try:
                self.probe.detach()
            except Exception:
                pass
        self.probe = None
        self.bypass = None
        self.previous = None
