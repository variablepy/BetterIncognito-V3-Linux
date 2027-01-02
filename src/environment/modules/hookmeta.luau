do
	local shadows = setmetatable({}, { __mode = "k" })
	local shadowcounts = setmetatable({}, { __mode = "k" })
	local slots = setmetatable({}, { __mode = "k" })
	local handles = setmetatable({}, { __mode = "k" })
	local methodstates = setmetatable({}, { __mode = "k" })
	local realgetmeta = nil
	local gamestate = nil

	local function newentry(hook, prev, base, target, key)
		local entry = {
			hook = hook,
			prev = prev,
			base = base,
			target = target,
			key = key,
			active = true,
		}
		local runner
		runner = function(...)
			if not entry.active then
				if entry.prev ~= nil then
					return entry.prev.hook(...)
				end
				if entry.base ~= nil then
					return entry.base(...)
				end
				return nil
			end
			if entry.prev ~= nil then
				return entry.prev.hook(...)
			end
			if entry.base ~= nil then
				return entry.base(...)
			end
			return nil
		end
		entry.runner = runner
		handles[runner] = entry
		return entry
	end

	local function getentry(target, key)
		local sl = slots[target]
		if sl == nil then
			return nil
		end
		return sl[key]
	end

	local function populatetable(target, key)
		local sl = slots[target]
		local shadow = shadows[target]
		if shadow == nil then
			shadow = {}
			shadows[target] = shadow
			shadowcounts[target] = 0
		end
		shadowcounts[target] += 1
		local meta = sl.meta
		for name, value in next, meta do
			if name ~= key then
				rawset(shadow, name, value)
			end
		end
		rawset(shadow, key, sl.base)
	end

	local function hooktable(target, key, hook, existing)
		local sl = slots[target]
		if sl == nil then
			sl = { meta = realgetmeta(target) }
			if type(sl.meta) ~= "table" then
				error("cannot hook metamethod on this object", 2)
			end
			local dispatcher = function(...)
				local top = getentry(target, key)
				if top == nil then
					return nil
				end
				return top.hook(...)
			end
			sl[key] = nil
			sl.base = rawget(sl.meta, key)
			sl.dispatchers = {}
			sl.dispatchers[key] = dispatcher
			slots[target] = sl
		end
		local top = sl[key]
		local base = sl.base
		local entry = newentry(hook, top, base, target, key)
		sl[key] = entry
		rawset(sl.meta, key, sl.dispatchers[key])
		if shadows[target] == nil then
			populatetable(target, key)
		else
			local shadow = shadows[target]
			rawset(shadow, key, base)
			if top == nil then
				shadowcounts[target] += 1
			end
		end
		return entry.runner
	end

	local function restoretable(target, key, entry)
		local sl = slots[target]
		if sl == nil then
			return nil
		end
		local prev = entry.prev
		entry.active = false
		handles[entry.runner] = nil
		sl[key] = prev
		local shadow = shadows[target]
		if shadow ~= nil then
			rawset(shadow, key, sl.base)
		end
		if prev == nil then
			rawset(sl.meta, key, sl.base)
			if shadow ~= nil then
				shadowcounts[target] -= 1
				if shadowcounts[target] <= 0 then
					shadows[target] = nil
					shadowcounts[target] = nil
				end
			end
		end
		return sl.base
	end

	local function setupgame()
		if gamestate ~= nil then
			return gamestate
		end
		local ok, proxy, meta = pcall(bi.objectproxy, bi.rawgame)
		if not ok or type(meta) ~= "table" then
			return nil
		end
		local baseindex = rawget(meta, "__index")
		if type(baseindex) ~= "function" then
			return nil
		end
		local state = {
			meta = meta,
			baseindex = baseindex,
			indexentry = nil,
			nameentry = nil,
			contexts = setmetatable({}, { __mode = "k" }),
			indexrunners = {},
		}
		local function indexrunner(...)
			local entry = state.indexentry
			if entry == nil then
				return baseindex(...)
			end
			if entry.prev ~= nil then
				return entry.prev.hook(...)
			end
			return baseindex(...)
		end
		state.indexrunner = indexrunner

		local function wrapmethod(key, fn)
			return function(self, ...)
				local running = coroutine.running()
				local ctx = state.contexts[running]
				local prevctx = ctx
				state.contexts[running] = { fn = fn, key = key, previous = prevctx }
				local prevmethod = methodstates[running]
				methodstates[running] = key
				local top = state.nameentry
				local results
				if top ~= nil then
					results = table.pack(top.hook(self, ...))
				else
					results = table.pack(fn(self, ...))
				end
				state.contexts[running] = prevctx
				methodstates[running] = prevmethod
				return table.unpack(results, 1, results.n)
			end
		end

		local function indexwrapper(self, key)
			local value = baseindex(self, key)
			if value == nil then
				return nil
			end
			local result = value
			local entry = state.indexentry
			if entry ~= nil then
				result = entry.hook(self, key)
			end
			if type(result) == "function" then
				return wrapmethod(key, result)
			end
			return result
		end

		rawset(meta, "__index", indexwrapper)
		gamestate = state
		return state
	end

	local function hookgame(target, key, hook, existing)
		local state = setupgame()
		if state == nil then
			error("cannot hook metamethod on this object", 2)
		end
		if key == "__namecall" then
			local entry = newentry(hook, state.nameentry, nil, target, key)
			local oldrunner = entry.runner
			local function namerunner(self, ...)
				local ctx = state.contexts[coroutine.running()]
				local fn = ctx ~= nil and ctx.fn or nil
				if entry.prev ~= nil then
					return entry.prev.hook(self, ...)
				end
				if fn == nil then
					error("attempt to call a nil value", 2)
				end
				return fn(self, ...)
			end
			entry.runner = namerunner
			handles[oldrunner] = nil
			handles[namerunner] = entry
			state.nameentry = entry
			return namerunner
		end
		local base = state.baseindex
		local entry = newentry(hook, state.indexentry, base, target, key)
		local function indexrunner(...)
			if entry.prev ~= nil then
				return entry.prev.hook(...)
			end
			return base(...)
		end
		entry.runner = indexrunner
		handles[entry.runner] = entry
		state.indexentry = entry
		return indexrunner
	end

	local function restoregame(target, key, entry)
		local state = gamestate
		if state == nil then
			return nil
		end
		entry.active = false
		handles[entry.runner] = nil
		if key == "__namecall" then
			state.nameentry = entry.prev
			return nil
		end
		local prev = entry.prev
		if prev ~= nil then
			state.indexentry = prev
		else
			state.indexentry = nil
		end
		return state.baseindex
	end

	local function isgame(target)
		if target == nil then
			return false
		end
		local proxy = bi.getfunc("game")
		if proxy ~= nil and target == proxy then
			return true
		end
		if target == bi.rawgame then
			return true
		end
		if type(bi.isdatamodel) == "function" then
			local ok, result = pcall(bi.isdatamodel, target)
			return ok and result == true
		end
		return false
	end

	local function hookmeta(target, key, hook)
		if type(target) ~= "table" and type(target) ~= "userdata" then
			error("invalid argument #1 to 'hookmetamethod' (table or userdata expected)", 2)
		end
		if type(key) ~= "string" then
			error("invalid argument #2 to 'hookmetamethod' (string expected)", 2)
		end
		if type(hook) ~= "function" then
			error("invalid argument #3 to 'hookmetamethod' (function expected)", 2)
		end
		local existing = handles[hook]
		if existing ~= nil and existing.active and existing.target == target and existing.key == key then
			if isgame(target) then
				return restoregame(target, key, existing)
			end
			return restoretable(target, key, existing)
		end
		if isgame(target) then
			return hookgame(target, key, hook, existing)
		end
		return hooktable(target, key, hook, existing)
	end

	local function installoverrides()
		local prevgetmeta = bi.getfunc("getmetatable")
		if type(prevgetmeta) == "function" then
			realgetmeta = prevgetmeta
			bi.addfunc("getmetatable", function(value)
				local shadow = shadows[value]
				if shadow ~= nil then
					return shadow
				end
				return prevgetmeta(value)
			end)
		end
		local prevgetmethod = bi.getfunc("getnamecallmethod")
		bi.addfunc("getnamecallmethod", function()
			local state = methodstates[coroutine.running()]
			if state ~= nil then
				return state
			end
			if type(prevgetmethod) == "function" then
				return prevgetmethod()
			end
			return nil
		end, "get_namecall_method")
	end

	bi.addfunc("hookmetamethod", hookmeta, "hook_meta_method")

	local oldfinish = bi.finish
	bi.finish = function(...)
		local results = table.pack(oldfinish(...))
		installoverrides()
		return table.unpack(results, 1, results.n)
	end
end
