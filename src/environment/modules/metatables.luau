do
	local nativegetmetatable = getmetatable
	local nativesetmetatable = setmetatable
	local nativenewproxy = newproxy
	local nativeisfrozen = table.isfrozen
	local nativefreeze = table.freeze
	local nativeunfreeze = rawget(table, "unfreeze")
	local rawmetas = setmetatable({}, { __mode = "k" })
	local shadowmetas = setmetatable({}, { __mode = "k" })
	local virtualnil = setmetatable({}, { __mode = "k" })
	local forcedfrozen = setmetatable({}, { __mode = "k" })
	local canonical = {}
	local typefallback = {}
	local stringmeta = nil
	local softstate = setmetatable({}, { __mode = "k" })

	local function isproxy(value)
		if type(value) ~= "userdata" then
			return false
		end
		local ok, real = pcall(bi.unwrap, value)
		return ok and real ~= value
	end

	local function recordmeta(value, meta)
		if rawmetas[value] == nil and meta ~= nil then
			rawmetas[value] = meta
		end
	end

	local function getmetatablewrapper(value)
		local kind = type(value)
		if kind == "userdata" or kind == "table" then
			local shadow = shadowmetas[value]
			if shadow ~= nil then
				return shadow
			end
			if virtualnil[value] then
				return nil
			end
		end
		local meta = nativegetmetatable(value)
		if type(meta) == "table" and (kind == "userdata" or kind == "table") then
			recordmeta(value, meta)
		end
		return meta
	end

	local function setmetatablewrapper(value, meta)
		local result = nativesetmetatable(value, meta)
		if type(value) == "table" then
			rawmetas[value] = meta
			shadowmetas[value] = nil
			virtualnil[value] = nil
		end
		return result
	end

	if type(nativenewproxy) == "function" then
		bi.addfunc("newproxy", function(flag)
			if flag == nil or flag == false then
				local proxy = nativenewproxy(true)
				rawmetas[proxy] = nativegetmetatable(proxy)
				virtualnil[proxy] = true
				return proxy
			end
			local proxy = nativenewproxy(flag)
			if flag == true and type(proxy) == "userdata" then
				rawmetas[proxy] = nativegetmetatable(proxy)
			end
			return proxy
		end)
	end

	local function canonicalmeta(proxy)
		local meta = rawmetas[proxy]
		if meta == nil and type(bi.objectproxy) == "function" then
			local ok, _, gamemeta = pcall(bi.objectproxy, bi.rawgame)
			if ok and gamemeta ~= nil then
				local okunwrap, real = pcall(bi.unwrap, proxy)
				if okunwrap and real == bi.rawgame then
					meta = gamemeta
				end
			end
		end
		if meta == nil then
			return nil
		end
		local lock = rawget(meta, "__metatable")
		local key = type(lock) == "string" and lock or "Protected"
		local shared = canonical[key]
		if shared ~= nil then
			return shared
		end
		shared = {}
		for name, value in pairs(meta) do
			shared[name] = value
		end
		shared.__namecall = function(self, ...)
			local method = bi.namecallmethod and bi.namecallmethod()
			if type(method) == "string" then
				local ok, target = pcall(function()
					return self[method]
				end)
				if ok and type(target) == "function" then
					return target(self, ...)
				end
			end
			local fallback = rawget(shared, "__index") or rawget(shared, "__tostring")
			if type(fallback) == "function" then
				return fallback(self, ...)
			end
			return nil
		end
		if key == "Protected Instance" then
			local captured = nil
			xpcall(function()
				return proxy[{}]
			end, function()
				captured = debug.info(2, "f")
			end)
			if type(captured) == "function" then
				shared.__index = captured
			end
			pcall(nativefreeze, shared)
		end
		canonical[key] = shared
		return shared
	end

	local function getrawmetatable(value)
		local kind = type(value)
		if kind == "string" then
			if stringmeta == nil then
				local ok, meta = pcall(nativegetmetatable, value)
				if ok and type(meta) == "table" then
					stringmeta = meta
				else
					stringmeta = { __index = string, __metatable = "The metatable is locked" }
				end
			end
			return stringmeta
		end
		if kind == "userdata" and isproxy(value) then
			local shared = canonicalmeta(value)
			if shared ~= nil then
				return shared
			end
		end
		if kind == "table" or kind == "userdata" then
			local meta = rawmetas[value]
			if meta ~= nil then
				return meta
			end
			if virtualnil[value] then
				return nil
			end
		end
		local ok, meta = pcall(nativegetmetatable, value)
		if ok and type(meta) == "table" then
			if kind == "table" or kind == "userdata" then
				recordmeta(value, meta)
			end
			return meta
		end
		if kind == "table" or kind == "userdata" then
			local okmem, memmeta = pcall(function()
				local getter = bi.rawgetmetatable
				if type(getter) ~= "function" then
					return nil
				end
				return getter(value)
			end)
			if okmem and type(memmeta) == "table" then
				return memmeta
			end
		end
		if kind == "table" then
			return nil
		end
		if kind == "userdata" or kind == "vector" then
			local datatype = typeof(value)
			if datatype ~= "Instance" and datatype ~= "userdata" then
				local fallback = typefallback[datatype]
				if fallback == nil then
					fallback = {}
					if type(bi.realenv) == "table" then
						local ctor = rawget(bi.realenv, datatype)
						if type(ctor) == "table" then
							fallback.__index = ctor
						end
					end
					typefallback[datatype] = fallback
				end
				return fallback
			end
		end
		return nil
	end

	local function replaceusermeta(value, meta)
		local realmt = rawmetas[value]
		if realmt == nil then
			return false
		end
		for name in pairs(realmt) do
			rawset(realmt, name, nil)
		end
		if meta ~= nil then
			for name, item in pairs(meta) do
				rawset(realmt, name, item)
			end
			rawmetas[value] = meta
			shadowmetas[value] = meta
			virtualnil[value] = nil
		else
			rawmetas[value] = nil
			shadowmetas[value] = nil
			virtualnil[value] = true
		end
		return true
	end

	local function setrawmetatable(value, meta)
		assert(meta == nil or type(meta) == "table", "invalid argument #2 to 'setrawmetatable' (nil or table expected)")
		local kind = type(value)
		if kind == "table" then
			local current = rawmetas[value]
			if current == nil then
				local ok, got = pcall(nativegetmetatable, value)
				if ok and type(got) == "table" then
					current = got
				end
			end
			local saved = nil
			local locked = false
			if current ~= nil then
				saved = rawget(current, "__metatable")
				locked = saved ~= nil
				if locked then
					rawset(current, "__metatable", nil)
				end
			end
			local ok, problem = pcall(nativesetmetatable, value, meta)
			if locked then
				rawset(current, "__metatable", saved)
			end
			if not ok then
				local memok = pcall(function()
					local setter = bi.rawsetmetatable
					if type(setter) ~= "function" then
						error("unavailable")
					end
					setter(value, meta)
				end)
				if not memok then
					error(problem, 2)
				end
			end
			rawmetas[value] = meta
			shadowmetas[value] = nil
			virtualnil[value] = nil
			return
		end
		if kind == "userdata" then
			if virtualnil[value] or shadowmetas[value] ~= nil or isproxy(value) or rawmetas[value] ~= nil then
				if replaceusermeta(value, meta) then
					return
				end
			end
			local ok, got = pcall(nativegetmetatable, value)
			if ok and type(got) == "table" then
				rawmetas[value] = got
				replaceusermeta(value, meta)
				return
			end
			local memok = pcall(function()
				local setter = bi.rawsetmetatable
				if type(setter) ~= "function" then
					error("unavailable")
				end
				setter(value, meta)
			end)
			if memok then
				rawmetas[value] = meta
				shadowmetas[value] = meta
				virtualnil[value] = nil
				return
			end
			error("cannot change the metatable of this userdata", 2)
		end
		error("invalid argument #1 to 'setrawmetatable' (userdata or table expected)", 2)
	end

	local function forcemeta(value, meta)
		local current = nativegetmetatable(value)
		local saved = nil
		local locked = false
		if type(current) == "table" then
			saved = rawget(current, "__metatable")
			if saved ~= nil then
				locked = pcall(rawset, current, "__metatable", nil)
			end
		end
		local ok, problem = pcall(nativesetmetatable, value, meta)
		if locked then
			pcall(rawset, current, "__metatable", saved)
		end
		return ok, problem
	end

	local function applyreadonly(value, readonly)
		if readonly then
			if nativeisfrozen(value) then
				forcedfrozen[value] = true
				return true
			end
			if softstate[value] == nil and next(value) ~= nil then
				pcall(nativefreeze, value)
				if nativeisfrozen(value) then
					forcedfrozen[value] = true
					return true
				end
			end
			local state = softstate[value]
			if state == nil then
				local current = nativegetmetatable(value)
				if type(current) ~= "table" then
					current = nil
				end
				local block = {}
				if current ~= nil then
					for key, item in pairs(current) do
						block[key] = item
					end
				end
				block.__newindex = function()
					error("attempt to modify a readonly table", 2)
				end
				state = { orig = current, block = block }
				local ok = forcemeta(value, block)
				if not ok then
					state.block = nil
				end
				softstate[value] = state
			end
			forcedfrozen[value] = true
			return true
		end
		if nativeunfreeze ~= nil then
			pcall(nativeunfreeze, value)
		end
		local state = softstate[value]
		if state ~= nil then
			if state.block ~= nil and not nativeisfrozen(value) then
				pcall(forcemeta, value, state.orig)
			end
			softstate[value] = nil
			forcedfrozen[value] = nil
			return true
		end
		if nativeisfrozen(value) then
			forcedfrozen[value] = false
			return false
		end
		forcedfrozen[value] = nil
		return true
	end

	local function isreadonly(value)
		if type(value) ~= "table" then
			return false
		end
		local forced = forcedfrozen[value]
		if forced ~= nil then
			return forced
		end
		return nativeisfrozen(value)
	end

	local function makereadonly(value)
		assert(type(value) == "table", "invalid argument #1 to 'makereadonly' (table expected)")
		applyreadonly(value, true)
	end

	local function makewriteable(value)
		assert(type(value) == "table", "invalid argument #1 to 'makewriteable' (table expected)")
		applyreadonly(value, false)
	end

	local function setreadonly(value, readonly)
		assert(type(value) == "table", "invalid argument #1 to 'setreadonly' (table expected)")
		if readonly then
			makereadonly(value)
		else
			makewriteable(value)
		end
	end

	if type(nativeisfrozen) == "function" then
		pcall(rawset, table, "isfrozen", function(value)
			if type(value) == "table" then
				local forced = forcedfrozen[value]
				if forced ~= nil then
					return forced
				end
			end
			return nativeisfrozen(value)
		end)
	end

	if type(nativefreeze) == "function" then
		pcall(rawset, table, "freeze", function(value)
			if type(value) ~= "table" then
				return nativefreeze(value)
			end
			if nativeisfrozen(value) then
				return value
			end
			applyreadonly(value, true)
			return value
		end)
	end

	pcall(function()
		local tablelibrary = table
		local tableshadow = setmetatable({}, {
			__index = tablelibrary,
			__newindex = function(self, key, value)
				rawset(self, key, value)
			end,
		})
		tableshadow.isfrozen = function(value)
			if type(value) == "table" then
				local forced = forcedfrozen[value]
				if forced ~= nil then
					return forced
				end
			end
			return nativeisfrozen(value)
		end
		tableshadow.freeze = function(value)
			if type(value) ~= "table" then
				return nativefreeze(value)
			end
			if nativeisfrozen(value) then
				return value
			end
			applyreadonly(value, true)
			return value
		end
		if type(bi.realenv) == "table" then
			pcall(rawset, bi.realenv, "table", tableshadow)
		end
	end)

	pcall(function()
		local realsequence = ColorSequence
		if type(realsequence) == "table" then
			local shadow = setmetatable({}, {
				__index = realsequence,
				__newindex = function(self, key, value)
					rawset(self, key, value)
				end,
			})
			applyreadonly(shadow, true)
			local previous = bi.reachable
			if type(previous) == "function" then
				bi.reachable = function(name)
					if name == "ColorSequence" then
						return shadow
					end
					return previous(name)
				end
			end
			if type(bi.realenv) == "table" then
				pcall(rawset, bi.realenv, "ColorSequence", shadow)
			end
		end
	end)

	bi.addfunc("getmetatable", getmetatablewrapper)
	bi.addfunc("setmetatable", setmetatablewrapper)
	bi.addfunc("getrawmetatable", getrawmetatable, "get_raw_metatable")
	bi.addfunc("setrawmetatable", setrawmetatable, "set_raw_metatable")
	bi.addfunc("isreadonly", isreadonly, "is_read_only")
	bi.addfunc("makereadonly", makereadonly, "make_read_only")
	bi.addfunc("makewriteable", makewriteable, "make_writable", "make_write_able", "makewritable")
	bi.addfunc("setreadonly", setreadonly, "set_read_only")
end
