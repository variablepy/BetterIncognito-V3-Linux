local function pack(...)
	return { n = select("#", ...), ... }
end

local cachetable = {}

cachetable.invalidate = function(object)
	bi.cacheinvalidate(object)
end

cachetable.iscached = function(object)
	return bi.cacheiscached(object)
end

cachetable.replace = function(object, replacement)
	bi.cachereplace(object, replacement)
end

cachetable.is_cached = cachetable.iscached
cachetable.is_invalidated = cachetable.invalidate
bi.addfunc("cache", cachetable)

local debugtable = rawget(bi.realenv, "debug") or debug
local nativeinfo = debugtable.info or debug.info

local function lookupname(fn)
	local name = nil
	local okname, found = pcall(nativeinfo, fn, "n")
	if okname and type(found) == "string" and found ~= "" then
		name = found
	end
	if name ~= nil then
		return name
	end
	local libraries = {
		task, math, string, table, os, coroutine, utf8, bit32,
	}
	if rawget(bi.realenv, "bit32") ~= nil then
		libraries[#libraries + 1] = rawget(bi.realenv, "bit32")
	end
	libraries[#libraries + 1] = debugtable
	for _, library in ipairs(libraries) do
		if type(library) == "table" then
			for key, value in pairs(library) do
				if value == fn and type(key) == "string" then
					return key
				end
			end
		end
	end
	for key, value in pairs(bi.realenv) do
		if value == fn and type(key) == "string" then
			return key
		end
	end
	return ""
end

local function getinfo(fn)
	if type(fn) ~= "function" then
		error("invalid argument #1 to 'debug.getinfo' (function expected)", 2)
	end
	local okline, firstline = pcall(nativeinfo, fn, "l")
	local oksource, source = pcall(nativeinfo, fn, "s")
	local what = "Lua"
	if (okline and firstline == -1) or (oksource and source == "[C]") then
		what = "C"
	end
	local numparams = 0
	local isvararg = 0
	local nups = 0
	local okarity, arity = pcall(function()
		return pack(nativeinfo(fn, "a"))
	end)
	if okarity and type(arity) == "table" and arity.n >= 1 and type(arity[1]) == "number" then
		if arity.n >= 2 then
			numparams = arity[1]
			if type(arity[2]) == "boolean" then
				isvararg = arity[2] and 1 or 0
			else
				isvararg = tonumber(arity[2]) or 0
			end
			nups = tonumber(arity[3]) or 0
		else
			local packed = arity[1]
			numparams = bit32 and bit32.band(bit32.rshift(packed, 8), 255) or math.floor(packed / 256) % 256
			isvararg = packed % 256 ~= 0 and 1 or 0
		end
	end
	if nups == 0 then
		pcall(function()
			local count = pack(nativeinfo(fn, "u"))
			if type(count[1]) == "number" then
				nups = count[1]
			end
		end)
	end
	return {
		func = fn,
		name = lookupname(fn),
		what = what,
		numparams = numparams,
		is_vararg = isvararg,
		nups = nups,
	}
end

local function isvalidlevel(level)
	if type(level) ~= "number" then
		return false
	end
	local ok, value = pcall(nativeinfo, level + 2, "f")
	return ok and value ~= nil
end

debugtable.getinfo = getinfo
debugtable.get_info = getinfo
debugtable.isvalidlevel = isvalidlevel
debugtable.is_valid_level = isvalidlevel
rawset(bi.realenv, "debug", debugtable)
rawset(bi.store, "debug", debugtable)

bi.addfunc("checkcaller", function()
	return (bi.gamedepth or 0) == 0
end, "check_caller")

