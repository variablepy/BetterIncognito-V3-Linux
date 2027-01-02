do
	local channels = {}
	local nextid = 0

	local function newconnection(handlers, entry)
		local connection = {}
		connection.Connected = true
		function connection.Disconnect()
			if not entry.active then
				connection.Connected = false
				return
			end
			entry.active = false
			connection.Connected = false
			local index = table.find(handlers, entry)
			if index ~= nil then
				table.remove(handlers, index)
			end
		end
		return connection
	end

	local function newsignal()
		local handlers = {}
		local waiters = {}
		local signal = {}

		function signal.Connect(self, callback)
			if type(callback) ~= "function" then
				error("invalid argument #1 to 'Connect' (function expected)", 2)
			end
			local entry = { callback = callback, active = true }
			handlers[#handlers + 1] = entry
			return newconnection(handlers, entry)
		end

		function signal.Once(self, callback)
			if type(callback) ~= "function" then
				error("invalid argument #1 to 'Once' (function expected)", 2)
			end
			local handle = nil
			handle = signal.Connect(signal, function(...)
				if handle ~= nil then
					handle:Disconnect()
				end
				callback(...)
			end)
			return handle
		end

		function signal.Wait(self)
			local thread = coroutine.running()
			if thread == nil then
				error("Signal:Wait must be called from a coroutine", 2)
			end
			local waiter = { thread = thread }
			waiters[#waiters + 1] = waiter
			local values = table.pack(coroutine.yield())
			return table.unpack(values, 1, values.n)
		end

		function signal.Fire(self, ...)
			local snapshot = table.clone(handlers)
			for index = 1, #snapshot do
				local entry = snapshot[index]
				if entry.active then
					pcall(entry.callback, ...)
				end
			end
			if #waiters > 0 then
				local waiting = waiters
				waiters = {}
				for index = 1, #waiting do
					local waiter = waiting[index]
					if coroutine.status(waiter.thread) == "suspended" then
						task.spawn(waiter.thread, ...)
					end
				end
			end
		end

		return signal
	end

	local function makechannel()
		local signal = newsignal()
		local channel = {}
		channel.Event = signal
		function channel.Fire(self, ...)
			signal.Fire(signal, ...)
		end
		return channel
	end

	bi.addfunc("createcommchannel", function()
		nextid += 1
		local id = nextid
		local channel = makechannel()
		channels[id] = channel
		return id, channel
	end, "create_comm_channel")

	bi.addfunc("getcommchannel", function(channelid)
		if type(channelid) ~= "number" then
			return nil
		end
		return channels[channelid]
	end, "get_comm_channel")

	if bi.getfunc("runonactor") == nil then
		bi.addfunc("runonactor", function(actor, code, ...)
			if type(code) ~= "string" then
				error("invalid argument #2 to 'runonactor' (string expected)", 2)
			end
			local args = table.pack(...)
			local chunk, problem = loadstring(code, "runonactor")
			if chunk == nil then
				error(tostring(problem), 2)
			end
			pcall(setfenv, chunk, bi.realenv)
			local function runner()
				local results = table.pack(pcall(chunk, actor, table.unpack(args, 1, args.n)))
				if not results[1] then
					pcall(warn, tostring(results[2]))
				end
			end
			task.spawn(runner)
		end, "run_on_actor")
	end
end
