do
	local parallelthreads = setmetatable({}, { __mode = "k" })
	local threadactors = setmetatable({}, { __mode = "k" })
	local records = {}

	local function deepcopy(value, seen)
		if type(value) ~= "table" then
			return value
		end
		local existing = seen[value]
		if existing ~= nil then
			return existing
		end
		local copy = {}
		seen[value] = copy
		for key, item in pairs(value) do
			copy[deepcopy(key, seen)] = deepcopy(item, seen)
		end
		return copy
	end

	if task ~= nil then
		task.desynchronize = function()
			parallelthreads[coroutine.running()] = true
		end
		task.synchronize = function()
			parallelthreads[coroutine.running()] = false
		end
	end

	bi.addfunc("isparallel", function()
		return parallelthreads[coroutine.running()] == true
	end, "is_parallel")

	bi.addfunc("getactorfromthread", function(thread)
		if type(thread) ~= "thread" then
			error("invalid argument #1 to 'getactorfromthread' (thread expected)", 2)
		end
		return threadactors[thread]
	end, "get_actor_from_thread")

	local function getall()
		local list = {}
		for index = 1, #records do
			list[#list + 1] = records[index].thread
		end
		return list
	end

	bi.addfunc("getactorthreads", function()
		return getall()
	end, "get_actor_threads")

	bi.addfunc("getactors", function()
		return getall()
	end, "get_actors")

	bi.addfunc("runonactor", function(actor, code, ...)
		if type(actor) ~= "userdata" then
			error("invalid argument #1 to 'runonactor' (Actor expected)", 2)
		end
		if type(code) ~= "string" then
			error("invalid argument #2 to 'runonactor' (string expected)", 2)
		end
		local chunk, problem = loadstring(code, "runonactor")
		if chunk == nil then
			error(tostring(problem), 2)
		end
		local actorenv = setmetatable({
			hookfunction = function()
				error("hookfunction is not supported in actor scripts", 2)
			end,
		}, { __index = bi.realenv })
		pcall(setfenv, chunk, actorenv)
		local args = table.pack(...)
		local seen = {}
		for index = 1, args.n do
			args[index] = deepcopy(args[index], seen)
		end
		local spawn = task.spawn
		spawn(function()
			local thread = coroutine.running()
			threadactors[thread] = actor
			records[#records + 1] = { thread = thread, actor = actor }
			local ok, problem2 = pcall(chunk, table.unpack(args, 1, args.n))
			if not ok then
				pcall(warn, tostring(problem2))
			end
		end)
	end, "run_on_actor")
end
