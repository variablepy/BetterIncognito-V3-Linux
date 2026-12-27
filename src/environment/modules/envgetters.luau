local nativegetfenv = getfenv
local runningthread = coroutine.running

local envproxies = setmetatable({}, { __mode = "k" })

local function proxifyenv(env)
	local cached = envproxies[env]
	if cached ~= nil then
		return cached
	end
	local proxy = {}
	envproxies[env] = proxy
	setmetatable(proxy, {
		__index = function(_, key)
			if key == "script" then
				local value = rawget(env, "script")
				if value ~= nil then
					return bi.protect(value)
				end
				return nil
			end
			return env[key]
		end,
		__newindex = function(_, key, value)
			rawset(env, key, value)
		end,
		__metatable = "Protected Environment",
	})
	return proxy
end

local function rememberenv(env)
	if type(env) ~= "table" then
		return env
	end
	local ok, owner = pcall(rawget, env, "script")
	if not ok or typeof(owner) ~= "Instance" then
		ok, owner = pcall(function()
			return env.script
		end)
	end
	if ok and typeof(owner) == "Instance" then
		bi.scriptenvinner = bi.scriptenvinner or setmetatable({}, { __mode = "k" })
		bi.scriptenvinner[owner] = env
	end
	return env
end

local function getfenv(target)
	if target == nil then
		return rememberenv(nativegetfenv(2))
	end
	if type(target) == "number" then
		if target >= 1 then
			return rememberenv(nativegetfenv(target + 1))
		end
		return rememberenv(nativegetfenv(target))
	end
	if type(target) == "function" and type(bi.rawfunction) == "function" then
		local raw = bi.rawfunction(target)
		if type(raw) == "function" and raw ~= target then
			local ok, env = pcall(nativegetfenv, raw)
			if ok and type(env) == "table" and env ~= bi.realenv then
				return proxifyenv(rememberenv(env))
			end
			if ok then
				return env
			end
		end
	end
	local ok, env = pcall(nativegetfenv, target)
	if ok and type(env) == "table" and env ~= bi.realenv and typeof(rawget(env, "script")) == "Instance" then
		return proxifyenv(rememberenv(env))
	end
	if ok then
		return env
	end
	return nativegetfenv(target)
end

rawset(bi.realenv, "getfenv", getfenv)
bi.store.getfenv = getfenv

local function scriptenv(target)
	local real = bi.unwrap(target)
	bi.scriptenvs = bi.scriptenvs or setmetatable({}, { __mode = "k" })
	local scriptenvs = bi.scriptenvs
	local env = scriptenvs[real]
	if env == nil then
		env = setmetatable({ script = target }, {
			__index = function(_, key)
				local inner = bi.scriptenvinner and bi.scriptenvinner[real]
				if inner ~= nil then
					return inner[key]
				end
				return bi.gameenv[key]
			end,
			__newindex = function(_, key, value)
				local inner = bi.scriptenvinner and bi.scriptenvinner[real]
				if inner ~= nil then
					inner[key] = value
					return
				end
				bi.gameenv[key] = value
			end,
		})
		scriptenvs[real] = env
	else
		rawset(env, "script", target)
	end
	return env
end

bi.addfunc("getsenv", function(target)
	if typeof(target) ~= "Instance" then
		error("invalid argument #1 to 'getsenv' (Instance expected)", 2)
	end
	return scriptenv(target)
end, "get_script_environment", "get_senv", "getscriptenvironment")

bi.addfunc("gettenv", function(thread)
	if thread == nil or thread == runningthread() then
		return nativegetfenv(0)
	end
	if type(thread) ~= "thread" then
		error("invalid argument #1 to 'gettenv' (thread expected)", 2)
	end
	if bi.threadscripts ~= nil then
		local owner = bi.threadscripts[thread]
		if owner ~= nil then
			return scriptenv(owner)
		end
	end
	local ok, env = pcall(nativegetfenv, thread)
	if ok and type(env) == "table" then
		return env
	end
	return nativegetfenv(0)
end, "get_tenv", "get_thread_env", "get_thread_environment", "getthreadenv", "getthreadenvironment")

bi.addfunc("getmenv", function(module)
	if typeof(module) ~= "Instance" or not module:IsA("ModuleScript") then
		error("invalid argument #1 to 'getmenv' (ModuleScript expected)", 2)
	end
	local real = bi.unwrap(module)
	local okrequire, result = pcall(bi.rawrequire, real)
	if not okrequire then
		return nil
	end
	local seen = {}
	local function find(value, depth)
		if depth > 4 then
			return nil
		end
		local kind = type(value)
		if kind == "function" then
			local okenv, env = pcall(nativegetfenv, value)
			if okenv and type(env) == "table" and rawget(env, "script") == real then
				return env
			end
			return nil
		end
		if kind ~= "table" then
			return nil
		end
		if seen[value] then
			return nil
		end
		seen[value] = true
		local items = {}
		local count = 0
		local okiterate = pcall(function()
			for _, item in pairs(value) do
				if count >= 256 then
					break
				end
				count += 1
				items[count] = item
			end
		end)
		if not okiterate then
			return nil
		end
		for index = 1, count do
			local found = find(items[index], depth + 1)
			if found ~= nil then
				return found
			end
		end
		return nil
	end
	local found = find(result, 0)
	if found ~= nil then
		return proxifyenv(found)
	end
	if type(result) == "table" then
		local okmeta, meta = pcall(getmetatable, result)
		if okmeta and type(meta) == "table" then
			for key, item in pairs(meta) do
				if key == "__index" and type(item) == "table" then
					found = find(item, 1)
					if found ~= nil then
						return proxifyenv(found)
					end
				end
			end
		end
	end
	return nil
end, "get_module_environment", "getmoduleenvironment")

bi.addfunc("getcallbackvalue", function(object, callback)
	if type(callback) ~= "string" then
		error("invalid argument #2 to 'getcallbackvalue' (string expected)", 2)
	end
	if bi.callbacknames == nil or not bi.callbacknames[callback] then
		error(tostring(callback) .. " is not a callback property", 2)
	end
	local real = bi.unwrap(object)
	if typeof(real) ~= "Instance" then
		error("invalid argument #1 to 'getcallbackvalue' (Instance expected)", 2)
	end
	local recorded = bi.getrecordedcallback(real, callback)
	if recorded ~= nil then
		return recorded
	end
	local ok, value = pcall(function()
		return object[callback]
	end)
	if ok and type(value) == "function" then
		return value
	end
	ok, value = pcall(function()
		return real[callback]
	end)
	if ok and type(value) == "function" then
		return bi.protect(value)
	end
	return nil
end, "get_callback_member", "get_callback_value", "getcallbackmember")

