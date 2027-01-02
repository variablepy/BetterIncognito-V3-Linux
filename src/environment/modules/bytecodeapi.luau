do
local stringsub = string.sub
local stringgsub = string.gsub
local tonumberfn = tonumber
local typefn = type
local tablecreate = table.create
local errorfn = error
local pcallfn = pcall
local httpservice = bi.rawgame:GetService("HttpService")

local function tokenpair()
	local token = httpservice:GenerateGUID(false)
	local compact = stringgsub(token, "%-", "")
	return token, compact
end

local function makechannel(compact, capacity)
	local marker = tonumberfn(stringsub(compact, 1, 8), 16)
	local channel = tablecreate(capacity)
	channel[1] = marker
	return channel
end

local function prepare(fn)
	local record = nil
	if bi.chunkrecord ~= nil then
		record = bi.chunkrecord(fn)
	end
	if record ~= nil and typefn(record.chunk) == "function" then
		fn = record.chunk
	end
	local nativeinfo = bi.nativeinfo
	if nativeinfo ~= nil then
		pcallfn(nativeinfo, fn, "l")
	end
	return fn
end

local function fetch(operation, fn)
	if typefn(fn) ~= "function" then
		errorfn("invalid argument #1 (function expected)", 2)
	end
	fn = prepare(fn)
	local token, compact = tokenpair()
	local channel = makechannel(compact, 2)
	channel[2] = fn
	local ok, body, problem = pcallfn(bi.bridge, operation, {
		token = token,
		capacities = { 2 },
	}, 60)
	channel[2] = nil
	channel[1] = nil
	if not ok then
		errorfn(body, 2)
	end
	if body == nil then
		errorfn(problem or "the bridge did not answer", 2)
	end
	return body
end

bi.addfunc("getfunctionbytecode", function(fn)
	return bi.base64decode(fetch("debug_bytecode", fn))
end, "get_function_bytecode")

bi.addfunc("getfunctionhash", function(fn)
	return fetch("debug_hash", fn)
end, "get_function_hash")
end
