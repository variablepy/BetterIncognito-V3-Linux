do
	local watchers = {}
	local polling = false

	local function newsignal()
		local handlers = {}
		local waiters = {}
		local signal = {}

		function signal.Connect(self, callback)
			assert(type(callback) == "function", "DirectoryWatcher: expected function")
			local entry = { callback = callback, active = true }
			table.insert(handlers, entry)
			return {
				Connected = true,
				Disconnect = function()
					if not entry.active then
						return
					end
					entry.active = false
					local index = table.find(handlers, entry)
					if index then
						table.remove(handlers, index)
					end
				end,
			}
		end

		function signal.Once(self, callback)
			local handle
			handle = signal.Connect(self, function(...)
				handle.Disconnect()
				callback(...)
			end)
			return handle
		end

		function signal.Wait(self)
			local waiter = { thread = coroutine.running() }
			table.insert(waiters, waiter)
			return coroutine.yield()
		end

		function signal.Fire(self, ...)
			local pending = waiters
			waiters = {}
			for index = 1, #pending do
				task.spawn(pending[index].thread, ...)
			end
			local copied = table.clone(handlers)
			for index = 1, #copied do
				local entry = copied[index]
				if entry.active then
					pcall(entry.callback, ...)
				end
			end
		end

		return signal
	end

	local function contenthash(value)
		if type(value) ~= "string" then
			return ""
		end
		local hash = 5381
		for index = 1, #value do
			hash = (hash * 33 + string.byte(value, index)) % 4294967296
		end
		return tostring(hash) .. ":" .. tostring(#value)
	end

	local function snapshot(root)
		local result = {}
		local listfiles = bi.getfunc("listfiles")
		local isfile = bi.getfunc("isfile")
		local readfile = bi.getfunc("readfile")
		if type(listfiles) ~= "function" then
			return result
		end
		local prefix = root
		if prefix ~= "" and prefix:sub(-1) ~= "/" and prefix:sub(-1) ~= "\\" then
			prefix = prefix .. "/"
		end
		local okentries, entries = pcall(listfiles, root, true)
		if not okentries or type(entries) ~= "table" then
			return result
		end
		for index = 1, #entries do
			local path = tostring(entries[index])
			local inside = true
			if prefix ~= "" then
				inside = path:sub(1, #prefix) == prefix
			end
			if path == root then
				inside = false
			end
			if inside then
				local maybe = true
				if type(isfile) == "function" then
					local okfile, value = pcall(isfile, path)
					maybe = okfile and value == true
				end
				if maybe and type(readfile) == "function" then
					local okread, data = pcall(readfile, path)
					if okread and type(data) == "string" then
						result[path] = contenthash(data)
					end
				end
			end
		end
		return result
	end

	local function poll()
		local current = {}
		for watcher in pairs(watchers) do
			current[#current + 1] = watcher
		end
		for index = 1, #current do
			local watcher = current[index]
			if watcher.active and watchers[watcher] then
				local newest = snapshot(watcher.path)
				local previous = watcher.files
				local changes = {}
				for path, value in pairs(newest) do
					local old = previous[path]
					if old == nil or old ~= value then
						changes[#changes + 1] = path
					end
				end
				for path in pairs(previous) do
					if newest[path] == nil then
						changes[#changes + 1] = path
					end
				end
				watcher.files = newest
				if watcher.active and #changes > 0 then
					table.sort(changes)
					for position = 1, #changes do
						if watcher.active then
							watcher.OnChanged.Fire(watcher.OnChanged, changes[position])
						end
					end
				end
			end
		end
	end

	local function ensureloop()
		if polling then
			return
		end
		polling = true
		task.spawn(function()
			while true do
				local any = false
				for watcher in pairs(watchers) do
					if watcher.active then
						any = true
						break
					end
				end
				if not any then
					break
				end
				poll()
				task.wait(0.1)
			end
			polling = false
		end)
	end

	local DirectoryWatcher = {}

	function DirectoryWatcher.new(path, callback)
		if type(path) == "function" then
			callback = path
			path = ""
		elseif path == nil then
			path = ""
		end
		path = tostring(path)
		if path:sub(-1) == "/" or path:sub(-1) == "\\" then
			path = path:sub(1, -2)
		end
		local watcher = {
			path = path,
			files = snapshot(path),
			active = true,
			OnChanged = newsignal(),
		}
		function watcher.Destroy(self)
			if not self.active then
				return
			end
			self.active = false
			watchers[self] = nil
		end
		if type(callback) == "function" then
			watcher.OnChanged.Connect(watcher.OnChanged, callback)
		end
		watchers[watcher] = true
		ensureloop()
		return watcher
	end

	bi.addfunc("DirectoryWatcher", DirectoryWatcher)
end
