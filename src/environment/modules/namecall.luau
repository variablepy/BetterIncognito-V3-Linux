do
	local running = coroutine.running
	local states = setmetatable({}, { __mode = "k" })
	local handlers = setmetatable({}, { __mode = "k" })
	local installed = setmetatable({}, { __mode = "k" })

	local function getmethod()
		return states[running()]
	end

	bi.namecallmethod = getmethod

	local function invoke(method, handler, self, ...)
		local current = running()
		local previous = states[current]
		states[current] = method
		local results = table.pack(pcall(handler, self, ...))
		states[current] = previous
		if not results[1] then
			error(results[2], 0)
		end
		return table.unpack(results, 2, results.n)
	end

	local function setup(proxy)
		local ok, meta = pcall(getmetatable, proxy)
		if not ok or type(meta) ~= "table" or installed[meta] or rawget(meta, "__namecall") ~= nil then
			return
		end
		installed[meta] = true
		local function index(self, key)
			if handlers[meta] == nil then
				return nil
			end
			return function(target, ...)
				local handler = handlers[meta]
				if handler == nil then
					return nil
				end
				return invoke(key, handler, target, ...)
			end
		end
		setmetatable(meta, {
			__newindex = function(t, key, value)
				if key == "__namecall" and rawget(t, "__namecall") == nil then
					handlers[t] = value
				else
					rawset(t, key, value)
				end
			end,
		})
		if rawget(meta, "__index") == nil then
			rawset(meta, "__index", index)
		end
	end

	local previousnewproxy = bi.getfunc("newproxy")
	if type(previousnewproxy) == "function" then
		bi.addfunc("newproxy", function(flag)
			local proxy = previousnewproxy(flag)
			if flag == true and type(proxy) == "userdata" then
				setup(proxy)
			end
			return proxy
		end)
	end

	bi.addfunc("getnamecallmethod", getmethod, "get_namecall_method")

	bi.addfunc("setnamecallmethod", function(method)
		if type(method) ~= "string" then
			error("invalid argument #1 to 'setnamecallmethod' (string expected)", 2)
		end
		states[running()] = method
	end, "set_namecall_method")
end
