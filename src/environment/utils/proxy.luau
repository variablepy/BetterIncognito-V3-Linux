do
	local nativeType = type
	local nativeTypeof = typeof
	local nativeTostring = tostring
	local nativegetmetatable = getmetatable
	local nativesetmetatable = setmetatable
	local outgoing = setmetatable({}, { __mode = "kv" })
	local incoming = setmetatable({}, { __mode = "k" })
	local callbacks = setmetatable({}, { __mode = "kv" })
	local proxyMetas = setmetatable({}, { __mode = "k" })
	local methodCaches = setmetatable({}, { __mode = "k" })
	local worklimits = { seconds = 0.006, checkEvery = 64, idleReset = 0.05 }
	local clock = os.clock
	local canYield = coroutine.isyieldable
	local waitForFrame = task and task.wait
	local workKey = {}
	local workState = { generation = 0, deadline = clock() + worklimits.seconds, lastCheck = clock() }

	function bi.workbudget(checkEvery)
		local interval = checkEvery or worklimits.checkEvery
		local remaining = interval
		return function()
			remaining -= 1
			if remaining > 0 then
				return
			end
			remaining = interval
			local now = clock()
			if now - workState.lastCheck >= worklimits.idleReset then
				workState.generation += 1
				workState.deadline = now + worklimits.seconds
			end
			workState.lastCheck = now
			if now < workState.deadline then
				return
			end
			if type(waitForFrame) == "function" and type(canYield) == "function" and canYield() then
				local generation = workState.generation
				waitForFrame()
				now = clock()
				if generation == workState.generation then
					workState.generation += 1
					workState.deadline = now + worklimits.seconds
				end
				workState.lastCheck = now
			end
		end
	end
	local valueTypes = {
		Axes = true, BrickColor = true, CFrame = true, Color3 = true,
		ColorSequence = true, ColorSequenceKeypoint = true, DateTime = true,
		Enum = true, EnumItem = true, Enums = true, Faces = true, Font = true,
		NumberRange = true, NumberSequence = true, NumberSequenceKeypoint = true,
		PhysicalProperties = true, Random = true, Ray = true, Rect = true,
		Region3 = true, Region3int16 = true, TweenInfo = true,
		UDim = true, UDim2 = true, Vector2 = true, Vector2int16 = true,
		Vector3 = true, Vector3int16 = true,
	}
	local protect, unwrap
	local foreignclosures = setmetatable({}, { __mode = "k" })

	local function isDataModel(value)
		if value == nil then
			return false
		end
		local real = incoming[value] or value
		return real == bi.rawgame
			or (nativeTypeof(real) == "Instance" and real.ClassName == "DataModel")
	end

	local function convertPack(convert, ...)
		local count = select("#", ...)
		if count == 0 then
			return
		elseif count == 1 then
			return convert(...)
		end
		local values = table.pack(...)
		local seen = nil
		local checkpoint = bi.workbudget()
		for index = 1, values.n do
			checkpoint()
			if seen == nil and nativeType(values[index]) == "table" then
				seen = {}
			end
			values[index] = convert(values[index], seen)
		end
		return table.unpack(values, 1, values.n)
	end

	local function copyTable(value, convert, seen)
		seen = seen or {}
		if seen[value] ~= nil then
			return seen[value]
		end
		local result = {}
		seen[value] = result
		local checkpoint = seen[workKey]
		if checkpoint == nil then
			checkpoint = bi.workbudget()
			seen[workKey] = checkpoint
		end
		for key, item in pairs(value) do
			checkpoint()
			result[convert(key, seen)] = convert(item, seen)
		end
		return result
	end

	unwrap = function(value, seen)
		local valueType = nativeType(value)
		if valueType ~= "userdata" and valueType ~= "table" and valueType ~= "function" then
			return value
		end
		local real = incoming[value]
		if real ~= nil then
			return real
		end
		if valueType == "function" then
			local cached = callbacks[value]
			if cached ~= nil then
				return cached
			end
			local callback = function(...)
				local args = table.pack(convertPack(protect, ...))
				bi.gamedepth = (bi.gamedepth or 0) + 1
				local results = table.pack(pcall(value, table.unpack(args, 1, args.n)))
				bi.gamedepth = bi.gamedepth - 1
				if not results[1] then
					error(results[2], 0)
				end
				return convertPack(unwrap, table.unpack(results, 2, results.n))
			end
			callbacks[value] = callback
			return callback
		end
		if valueType == "table" and nativeTypeof(value) == "table" then
			return copyTable(value, unwrap, seen)
		end
		return value
	end

	local function objectIndex(proxy, key)
		if bi.methodblocked(key) then
			error("This method is disabled for security reasons", 2)
		end
		local real = incoming[proxy]
		if bi.identityblocked ~= nil and bi.identityblocked(real, key) then
			error("This member is not accessible at the current identity", 2)
		end
		local value = real[key]
		if nativeType(value) ~= "function" then
			return protect(value)
		end
		local methods = methodCaches[proxy]
		if methods == nil then
			methods = {}
			methodCaches[proxy] = methods
		end
		local cached = methods[key]
		if cached ~= nil and cached.source == value then
			return cached.call
		end
		local call = function(receiver, ...)
			if incoming[receiver] ~= real then
				error("Invalid receiver for protected method", 2)
			end
			if key == "IsStudio" and nativeTypeof(real) == "Instance" and real.ClassName == "RunService" then
				return true
			end
			return convertPack(protect, value(real, convertPack(unwrap, ...)))
		end
		methods[key] = { source = value, call = call }
		foreignclosures[call] = true
		return call
	end

	local callbackvalues = setmetatable({}, { __mode = "k" })
	bi.callbacknames = {
		OnInvoke = true,
		OnClientInvoke = true,
		OnServerInvoke = true,
		OnClose = true,
	}

	function bi.recordcallback(target, key, value)
		if not bi.callbacknames[key] then
			return
		end
		local record = callbackvalues[target]
		if record == nil then
			if value == nil then
				return
			end
			record = {}
			callbackvalues[target] = record
		end
		record[key] = value
	end

	function bi.getrecordedcallback(target, key)
		local record = callbackvalues[target]
		if record == nil then
			return nil
		end
		return record[key]
	end

	local function objectNewIndex(proxy, key, value)
		if bi.methodblocked(key) then
			error("This method is disabled for security reasons", 2)
		end
		local real = incoming[proxy]
		if bi.identityblocked ~= nil and bi.identityblocked(real, key) then
			error("This member is not accessible at the current identity", 2)
		end
		if bi.callbacknames[key] then
			bi.recordcallback(real, key, value)
		end
		incoming[proxy][key] = unwrap(value)
	end

	local function objectTostring(proxy)
		return nativeTostring(incoming[proxy])
	end

	local function wrapNative(real, kind)
		local proxy = newproxy(true)
		local meta = getmetatable(proxy)
		if real == bi.rawgame then
			proxyMetas[proxy] = meta
		end
		outgoing[real] = proxy
		incoming[proxy] = real
		meta.__index = objectIndex
		meta.__newindex = objectNewIndex
		meta.__tostring = objectTostring
		meta.__metatable = kind == "Instance" and "Protected Instance" or ("Protected " .. kind)
		return proxy
	end

	protect = function(value, seen)
		local valueType = nativeType(value)
		if valueType ~= "userdata" and valueType ~= "table" and valueType ~= "function" then
			return value
		end
		local real = incoming[value]
		local native = real or value
		local kind = nativeTypeof(native)
		if native == bi.rawgame or (kind == "Instance" and native.ClassName == "DataModel") then
			error("This method is disabled for security reasons", 2)
		end
		if real ~= nil then
			return value
		end
		local cached = outgoing[value]
		if cached ~= nil then
			return cached
		end
		if kind == "Instance" or kind == "RBXScriptSignal" or kind == "RBXScriptConnection" then
			return wrapNative(value, kind)
		end
		if valueType == "userdata" and not valueTypes[kind] then
			return wrapNative(value, kind)
		end
		if valueType == "table" then
			local copied = copyTable(value, protect, seen)
			outgoing[value] = copied
			incoming[copied] = value
			local okmeta, meta = pcall(nativegetmetatable, value)
			if okmeta and type(meta) == "table" then
				local okcopy, copiedmeta = pcall(protect, meta, seen)
				if okcopy and type(copiedmeta) == "table" and copiedmeta ~= copied then
					pcall(nativesetmetatable, copied, copiedmeta)
				end
			end
			return copied
		end
		if valueType == "function" then
			local call = function(...)
				local args = table.pack(convertPack(unwrap, ...))
				bi.gamedepth = (bi.gamedepth or 0) + 1
				local results = table.pack(pcall(value, table.unpack(args, 1, args.n)))
				bi.gamedepth = bi.gamedepth - 1
				if not results[1] then
					error(results[2], 0)
				end
				return convertPack(protect, table.unpack(results, 2, results.n))
			end
			outgoing[value] = call
			incoming[call] = value
			foreignclosures[call] = true
			return call
		end
		return value
	end

	function bi.registerproxy(real, proxy)
		outgoing[real] = proxy
		incoming[proxy] = real
	end

	function bi.objectproxy(real)
		assert(real == bi.rawgame, "Only the DataModel proxy can be configured")
		local proxy = outgoing[real] or wrapNative(real, nativeTypeof(real))
		local meta = proxyMetas[proxy]
		assert(meta ~= nil, "Protected object metadata unavailable")
		return proxy, meta
	end

	function bi.isdatamodel(value)
		return isDataModel(value)
	end

	function bi.protect(value)
		return protect(value)
	end

	function bi.enumeratedinstance(real)
		if real == bi.rawgame or real.ClassName == "DataModel" then
			return nil
		end
		return outgoing[real] or wrapNative(real, "Instance")
	end

	function bi.isforeignclosure(fn)
		return foreignclosures[fn] == true
	end

	function bi.cloneinstance(value)
		local real = incoming[value] or value
		if nativeTypeof(real) ~= "Instance" then
			error("cloneref: Instance expected", 2)
		end
		if real == bi.rawgame or real.ClassName == "DataModel" then
			error("This method is disabled for security reasons", 2)
		end
		local proxy = newproxy(true)
		local meta = getmetatable(proxy)
		meta.__index = objectIndex
		meta.__newindex = objectNewIndex
		meta.__tostring = objectTostring
		meta.__metatable = "Protected Instance"
		incoming[proxy] = real
		return proxy
	end

	function bi.unwrap(value)
		return unwrap(value)
	end

	function bi.rawfunction(value)
		return incoming[value]
	end

	function bi.cacheinvalidate(value)
		local real = incoming[value] or value
		if real ~= nil then
			outgoing[real] = nil
		end
	end

	function bi.cacheiscached(value)
		local real = incoming[value] or value
		if nativeTypeof(real) ~= "Instance" then
			return false
		end
		return outgoing[real] ~= nil
	end

	function bi.cachereplace(value, replacement)
		local real = incoming[value] or value
		local newreal = incoming[replacement] or replacement
		if nativeTypeof(real) ~= "Instance" or nativeTypeof(newreal) ~= "Instance" then
			error("cache.replace: Instance expected", 2)
		end
		local proxy = outgoing[newreal]
		if proxy == nil then
			proxy = wrapNative(newreal, "Instance")
		end
		outgoing[real] = proxy
		incoming[proxy] = newreal
	end

	function bi.realvalue(value)
		local real = incoming[value]
		if real ~= nil then
			return real
		end
		return value
	end

	function bi.callprotected(callback, ...)
		return convertPack(protect, callback(convertPack(unwrap, ...)))
	end

	function bi.serviceproxy(_, real)
		return protect(real)
	end

	bi.addfunc("typeof", function(value)
		local real = incoming[value]
		return nativeTypeof(real ~= nil and real or value)
	end)
end
