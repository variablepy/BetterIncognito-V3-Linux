do
	local function newsignal()
		local handlers = {}
		local signal = {}

		local function disconnectentry(entry)
			if not entry.active then
				return
			end
			entry.active = false
			entry.connection.Connected = false
			local index = table.find(handlers, entry)
			if index ~= nil then
				table.remove(handlers, index)
			end
		end

		local function addhandler(callback, once)
			assert(type(callback) == "function", "Signal: expected function")
			local entry = { callback = callback, active = true, once = once }
			local connection = { Connected = true }
			connection.Disconnect = function()
				disconnectentry(entry)
			end
			entry.connection = connection
			table.insert(handlers, entry)
			return connection
		end

		function signal.Connect(_, callback)
			return addhandler(callback, false)
		end

		function signal.Once(_, callback)
			return addhandler(callback, true)
		end

		function signal.Wait(_)
			local thread = coroutine.running()
			local connection
			connection = signal.Connect(nil, function(...)
				connection.Disconnect()
				task.spawn(thread, ...)
			end)
			local packed = table.pack(coroutine.yield())
			return table.unpack(packed, 1, packed.n)
		end

		function signal.Fire(_, ...)
			local snapshot = {}
			for index = 1, #handlers do
				snapshot[index] = handlers[index]
			end
			for index = 1, #snapshot do
				local entry = snapshot[index]
				if entry.active then
					if entry.once then
						disconnectentry(entry)
					end
					pcall(entry.callback, ...)
				end
			end
		end

		return signal
	end

	local signalclass = {}
	function signalclass.new()
		return newsignal()
	end

	bi.addfunc("Signal", signalclass)
end
