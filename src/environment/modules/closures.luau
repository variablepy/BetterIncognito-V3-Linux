local originalload = nil

pcall(function()
	originalload = loadstring
end)

local wrapper = nil
local nativechecked = false
local nativeavailable = false
local hostfolder = nil
local loadslots = {}
local chunkcounter = 0

local rawgetfn = rawget
local rawsetfn = rawset
local pairsfn = pairs
local typefn = type
local pcallfn = pcall
local errorfn = error
local selectfn = select
local rawequalfn = rawequal
local getfenvfn = getfenv
local setfenvfn = setfenv
local unpackfn = unpack or table.unpack
local stringsub = string.sub
local stringformat = string.format
local stringfind = string.find
local tostringfn = tostring
local runningfn = coroutine.running
local nativeinfo = debug.info

local function pack(...)
	return { n = selectfn("#", ...), ... }
end

local records = setmetatable({}, { __mode = "k" })
local envstates = setmetatable({}, { __mode = "k" })

local function chunkid(chunkname)
	local first = stringsub(chunkname, 1, 1)
	local length = #chunkname
	if first == "=" then
		if length <= 256 then
			return stringsub(chunkname, 2)
		end
		return stringsub(chunkname, 2, 256)
	elseif first == "@" then
		if length <= 256 then
			return stringsub(chunkname, 2)
		end
		return "..." .. stringsub(chunkname, length - 251)
	end
	local newline = stringfind(chunkname, "[\r\n]")
	local linelen = newline and (newline - 1) or length
	if linelen > 241 then
		linelen = 241
	end
	if linelen < length then
		return stringformat("[string \"%s...\"]", stringsub(chunkname, 1, linelen))
	end
	return stringformat("[string \"%s\"]", chunkname)
end

local function displayname(chunkname, source)
	local display = chunkname
	if display == nil then
		display = source or ""
	end
	return chunkid(display)
end

local function iswrapped(fn)
	local record = records[fn]
	return record ~= nil and record.wrapper == fn
end

local function wrappedchunk(fn)
	local record = records[fn]
	if record ~= nil and record.chunk == fn then
		return record.wrapper
	end
	return nil
end

local function remapinfo(fn, options, ...)
	if typefn(fn) == "number" then
		if fn <= 0 or typefn(options) ~= "string" then
			return nativeinfo(fn + 1, options, ...)
		end
		local logical = 0
		local scan = 2
		local found = nil
		while true do
			local current = nativeinfo(scan, "f")
			if current == nil then
				break
			end
			local skip = false
			if iswrapped(current) then
				skip = true
			elseif current == pcallfn then
				local inner = nativeinfo(scan - 1, "f")
				if inner ~= nil and wrappedchunk(inner) ~= nil then
					skip = true
				end
			end
			if not skip then
				logical += 1
				if logical == fn then
					found = scan
					break
				end
			end
			scan += 1
		end
		if found == nil then
			return
		end
		local values = pack(nativeinfo(found, options, ...))
		local target = wrappedchunk(nativeinfo(found, "f"))
		if target ~= nil then
			local slot = 0
			for index = 1, #options do
				local option = stringsub(options, index, index)
				if option == "a" then
					slot += 2
				else
					slot += 1
					if option == "f" then
						values[slot] = target
					end
				end
			end
		end
		return unpackfn(values, 1, values.n)
	end
	if typefn(fn) == "thread" and typefn(options) == "number" then
		if fn == runningfn() then
			return nativeinfo(fn, options + 1, ...)
		end
		return nativeinfo(fn, options, ...)
	end
	local record = typefn(fn) == "function" and records[fn] or nil
	if record == nil or typefn(options) ~= "string" then
		return nativeinfo(fn, options, ...)
	end
	local values = {}
	local count = 0
	for index = 1, #options do
		local option = stringsub(options, index, index)
		if option == "s" then
			count += 1
			values[count] = record.source
		elseif option == "f" then
			count += 1
			values[count] = fn
		else
			local result = pack(nativeinfo(record.chunk, option, ...))
			for position = 1, result.n do
				count += 1
				values[count] = result[position]
			end
		end
	end
	return unpackfn(values, 1, count)
end

local debugtable = {}
local nativeglobal = rawgetfn(bi.realenv, "debug") or debug
for key, value in pairsfn(nativeglobal) do
	debugtable[key] = value
end
debugtable.info = remapinfo
rawsetfn(bi.realenv, "debug", debugtable)

local function wrapchunk(chunk, chunkname, source)
	local env = getfenvfn(chunk)
	local display = displayname(chunkname, source)
	local wrapper = nil
	local function syncin(target)
		local owned = envstates[env]
		if owned == nil then
			owned = {}
			envstates[env] = owned
		end
		for key in pairsfn(owned) do
			if rawgetfn(target, key) == nil and rawgetfn(env, key) ~= nil then
				rawsetfn(env, key, nil)
			end
		end
		local base = {}
		for key, value in pairsfn(target) do
			rawsetfn(env, key, value)
			owned[key] = true
			base[key] = value
		end
		return base
	end
	local function syncout(target, base)
		if base == nil then
			return
		end
		local owned = envstates[env]
		for key, value in pairsfn(env) do
			local previous = base[key]
			if previous == nil or not rawequalfn(previous, value) then
				rawsetfn(target, key, value)
				if owned ~= nil then
					owned[key] = true
				end
			end
		end
		for key, value in pairsfn(base) do
			if value ~= nil and rawgetfn(env, key) == nil then
				rawsetfn(target, key, nil)
			end
		end
	end
	wrapper = function(...)
		local target = getfenvfn(wrapper)
		if typefn(target) ~= "table" then
			target = bi.realenv
		end
		local base = syncin(target)
		local returned = pack(pcallfn(chunk, ...))
		syncout(target, base)
		if not returned[1] then
			errorfn(returned[2], 0)
		end
		return unpackfn(returned, 2, returned.n)
	end
	local record = { chunk = chunk, source = display, wrapper = wrapper }
	records[wrapper] = record
	records[chunk] = record
	return wrapper
end

local function nativeload()
	if nativechecked then
		return nativeavailable and originalload or nil
	end
	nativechecked = true
	if type(originalload) ~= "function" or originalload == wrapper then
		return nil
	end
	local ok, chunk = pcall(originalload, "return 1")
	nativeavailable = ok and type(chunk) == "function"
	return nativeavailable and originalload or nil
end

local function gethost()
	if hostfolder ~= nil and hostfolder.Parent ~= nil then
		return hostfolder
	end
	local ok, service = pcall(function()
		return bi.rawgame:GetService("CoreGui")
	end)
	if not ok or service == nil then
		return nil
	end
	local found = service:FindFirstChild("bihost")
	if found == nil then
		local okmake, made = pcall(function()
			local folder = Instance.new("Folder")
			folder.Name = "bihost"
			folder.Parent = service
			return folder
		end)
		if not okmake then
			return nil
		end
		found = made
	end
	hostfolder = found
	return hostfolder
end

local function getloadslot(folder, slotindex)
	local cached = loadslots[slotindex]
	if cached ~= nil and cached.Parent == folder then
		return cached
	end
	local slotname = "bi_load_" .. tostring(slotindex)
	local piece = folder:FindFirstChild(slotname)
	if piece == nil or piece.ClassName ~= "ModuleScript" then
		local okmake, made = pcall(function()
			local module = Instance.new("ModuleScript")
			module.Name = slotname
			module.Parent = folder
			return module
		end)
		if not okmake then
			return nil
		end
		piece = made
	end
	loadslots[slotindex] = piece
	return piece
end

bi.addfunc("loadstring", function(source, chunkname)
	if typefn(source) ~= "string" then
		return nil, "invalid argument #1 to 'loadstring' (string expected)"
	end
	if chunkname ~= nil and typefn(chunkname) ~= "string" then
		if typefn(chunkname) == "number" then
			chunkname = tostringfn(chunkname)
		else
			errorfn("invalid argument #2 to 'loadstring' (string expected, got " .. typefn(chunkname) .. ")", 0)
		end
	end
	if stringsub(source, 1, 8) == "\82\122\16\74\91\50\9\224" or stringsub(source, 1, 2) == "\14\3" then
		return nil, "attempt to load a binary chunk"
	end
	if source == "" then
		return wrapchunk(function() end, chunkname, source)
	end

	local display = displayname(chunkname, source)
	local loader = nativeload()
	if loader ~= nil then
		local ok, chunk, message = pcall(loader, source, chunkname)
		if ok and typefn(chunk) == "function" then
			return wrapchunk(chunk, chunkname, source)
		end
		if ok then
			return nil, message or "loadstring failed"
		end
	end

	local folder = gethost()
	if folder == nil then
		return nil, "the compile host is unavailable"
	end

	chunkcounter += 1
	local slotindex = ((chunkcounter - 1) % 16) + 1
	local piece = getloadslot(folder, slotindex)
	if piece == nil then
		return nil, "the compile host is unavailable"
	end

	local path = "/chunk?c=" .. piece.Name .. "&n=" .. bi.urlEncode("=" .. display)
	local body, code = bi.httpPost(path, source, 8)
	if code == 200 then
		local ok, chunk = pcall(bi.rawrequire, bi.unwrap(piece))
		if ok and typefn(chunk) == "function" then
			return wrapchunk(chunk, chunkname, source)
		end
		return nil, tostring(chunk)
	end
	return nil, body or ("the compile service failed: " .. tostring(code))
end)

wrapper = rawget(bi.store, "loadstring")

local function isexecutorclosure(fn)
	if type(fn) ~= "function" then
		return false
	end
	if bi.executorclosures[fn] then
		return true
	end
	if bi.isforeignclosure(fn) then
		return false
	end
	local okline, firstline = pcall(function()
		return debug.info(fn, "l")
	end)
	if okline and firstline == -1 then
		return false
	end
	local okfenv, fnEnv = pcall(function()
		return getfenv(fn)
	end)
	return okfenv and fnEnv == bi.realenv
end

bi.addfunc("isexecutorclosure", isexecutorclosure, "is_executor_closure")
bi.addfunc("checkclosure", isexecutorclosure)
bi.addfunc("isourclosure", isexecutorclosure)

local function iscclosure(fn)
	assert(type(fn) == "function", "expected function")
	local ok, firstline = pcall(debug.info, fn, "l")
	return ok and firstline == -1
end

local function islclosure(fn)
	assert(type(fn) == "function", "expected function")
	local ok, firstline = pcall(debug.info, fn, "l")
	return ok and firstline ~= -1
end

bi.addfunc("iscclosure", iscclosure)
bi.addfunc("islclosure", islclosure)

local newcclosures = setmetatable({}, { __mode = "k" })

local function newcclosure(fn)
	assert(typefn(fn) == "function", "newcclosure: function expected")
	local wrapper = function(...)
		return fn(...)
	end
	records[wrapper] = { chunk = nativeinfo, source = "[C]" }
	newcclosures[wrapper] = true
	bi.executorclosures[wrapper] = true
	return wrapper
end

local function isnewcclosure(fn)
	return typefn(fn) == "function" and newcclosures[fn] == true
end

local function newlclosure(fn)
	assert(typefn(fn) == "function", "newlclosure: function expected")
	local wrapper = function(...)
		return fn(...)
	end
	bi.executorclosures[wrapper] = true
	return wrapper
end

local function cloneref(instance)
	return bi.cloneinstance(instance)
end

bi.addfunc("newcclosure", newcclosure, "new_c_closure")
bi.addfunc("isnewcclosure", isnewcclosure, "is_new_cclosure")
bi.addfunc("newlclosure", newlclosure, "new_l_closure")
bi.addfunc("cloneref", cloneref, "clone_ref", "clone_reference", "clonereference")

function bi.registercfunction(fn, chunk, source)
	records[fn] = { chunk = chunk or fn, source = source or "[C]" }
end

bi.requirecache = bi.requirecache or setmetatable({}, { __mode = "k" })

bi.addfunc("require", function(target)
	local real = bi.unwrap(target)
	local cache = bi.requirecache
	local cached = cache[real]
	if cached ~= nil then
		return cached.value
	end
	local host = nil
	local root = nil
	local okkind, ismodule = pcall(function()
		return typeof(real) == "Instance" and real:IsA("ModuleScript")
	end)
	if okkind and ismodule then
		local okroot, found = pcall(function()
			local current = real
			while current.Parent ~= nil do
				current = current.Parent
			end
			return current
		end)
		if okroot and found ~= nil and found ~= bi.rawgame then
			pcall(function()
				host = bi.rawgame:GetService("ReplicatedStorage")
			end)
			if host ~= nil then
				root = found
				pcall(function()
					root.Parent = host
				end)
			end
		end
	end
	local okrequire, result = pcall(bi.rawrequire, real)
	if not okrequire then
		error(result, 2)
	end
	cache[real] = { value = result }
	return result
end)
