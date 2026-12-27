do
	local nativetypeof = typeof
	local clock = os.clock
	local nativeinfo = debug.info

	local scriptthreads = setmetatable({}, { __mode = "k" })
	local threadscripts = setmetatable({}, { __mode = "k" })
	bi.threadscripts = threadscripts

	local runningset = setmetatable({}, { __mode = "k" })
	local runknown = false
	local lastrefresh = nil

	local function refreshrunning()
		if lastrefresh ~= nil and clock() - lastrefresh < 1 then
			return
		end
		lastrefresh = clock()
		local getter = bi.getfunc("getrunningscripts")
		if type(getter) ~= "function" then
			return
		end
		local ok, list = pcall(getter, false)
		if not ok or type(list) ~= "table" or #list == 0 then
			return
		end
		for index = 1, #list do
			local real = bi.unwrap(list[index])
			if real ~= nil then
				runningset[real] = true
			end
		end
		runknown = true
	end

	local function issource(real)
		local ok, kind = pcall(function()
			return real.ClassName
		end)
		if not ok or type(kind) ~= "string" then
			return false
		end
		return kind == "LocalScript" or kind == "ModuleScript" or kind == "Script" or kind == "CoreScript"
	end

	local getsenvfn = nil

	local function scriptenv(script)
		if getsenvfn == nil then
			getsenvfn = bi.getfunc("getsenv") or false
		end
		if getsenvfn == false then
			return nil
		end
		local ok, env = pcall(getsenvfn, script)
		if ok and type(env) == "table" then
			return env
		end
		return nil
	end

	local function makethread(real, script)
		local thread = coroutine.create(function() end)
		threadscripts[thread] = script
		scriptthreads[real] = thread
		local env = scriptenv(script)
		if env ~= nil then
			pcall(setfenv, thread, env)
		end
		return thread
	end

	bi.addfunc("getscriptthread", function(script)
		if nativetypeof(script) ~= "Instance" then
			error("invalid argument #1 to 'getscriptthread' (LuaSourceContainer expected)", 2)
		end
		local real = bi.unwrap(script)
		if not issource(real) then
			error("invalid argument #1 to 'getscriptthread' (LuaSourceContainer expected)", 2)
		end
		local cached = scriptthreads[real]
		if cached ~= nil then
			return cached
		end
		refreshrunning()
		if runknown and not runningset[real] then
			return nil
		end
		return makethread(real, bi.protect(real))
	end, "get_script_thread")

	bi.addfunc("getscriptfromthread", function(thread)
		if type(thread) ~= "thread" then
			error("invalid argument #1 to 'getscriptfromthread' (thread expected)", 2)
		end
		return threadscripts[thread]
	end, "get_script_from_thread")

	local function envscript(fn)
		if type(fn) ~= "function" then
			return nil
		end
		if bi.executorclosures[fn] or (bi.fakecfunctions ~= nil and bi.fakecfunctions[fn]) then
			return nil
		end
		local ok, env = pcall(getfenv, fn)
		if not ok or type(env) ~= "table" then
			return nil
		end
		if env == bi.realenv or env == bi.gameenv then
			return nil
		end
		local okget, script = pcall(function()
			return env.script
		end)
		if not okget or nativetypeof(script) ~= "Instance" then
			return nil
		end
		return script
	end

	bi.addfunc("getcallingscript", function()
		local level = 1
		while level <= 128 do
			local fn = nativeinfo(level, "f")
			if fn == nil then
				break
			end
			local found = envscript(fn)
			if found ~= nil then
				return bi.protect(found)
			end
			level = level + 1
		end
		return nil
	end, "get_calling_script")
end
