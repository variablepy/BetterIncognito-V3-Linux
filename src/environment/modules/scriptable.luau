do
	local scriptable = setmetatable({}, { __mode = "k" })
	local hooked = setmetatable({}, { __mode = "k" })
	local aliases = {
		size_xml = "Size",
		heat_xml = "Heat",
		shape_xml = "Shape",
		color_xml = "Color",
	}

	local function realof(object)
		local real = bi.unwrap(object)
		if real == nil then
			return object
		end
		return real
	end

	local function installhook(object)
		if bi.unwrap(object) == object then
			return
		end
		if hooked[object] then
			return
		end
		local ok, meta = pcall(getrawmetatable, object)
		if not ok or type(meta) ~= "table" then
			return
		end
		local oldindex = rawget(meta, "__index")
		if type(oldindex) ~= "function" then
			return
		end
		local wrapper = {}
		for key, value in pairs(meta) do
			wrapper[key] = value
		end
		wrapper.__index = function(self, key)
			local real = realof(self)
			local state = scriptable[real]
			if state ~= nil and state[key] == true then
				local alias = aliases[key]
				if alias ~= nil then
					local good, value = pcall(function()
						return real[alias]
					end)
					if good then
						return bi.protect(value)
					end
				end
				local good, value = pcall(function()
					return real[key]
				end)
				if good then
					return bi.protect(value)
				end
			end
			return oldindex(self, key)
		end
		local done = pcall(setrawmetatable, object, wrapper)
		if done then
			hooked[object] = true
		end
	end

	bi.addfunc("isscriptable", function(object, property)
		if typeof(object) ~= "Instance" then
			error("invalid argument #1 (Instance expected)", 2)
		end
		if type(property) ~= "string" then
			error("invalid argument #2 (string expected)", 2)
		end
		local real = realof(object)
		local state = scriptable[real]
		if state ~= nil and state[property] ~= nil then
			return state[property]
		end
		if aliases[property] ~= nil then
			return false
		end
		local ok = pcall(function()
			return real[property]
		end)
		return ok
	end, "is_scriptable")

	bi.addfunc("setscriptable", function(object, property, flag)
		if typeof(object) ~= "Instance" then
			error("invalid argument #1 (Instance expected)", 2)
		end
		if type(property) ~= "string" then
			error("invalid argument #2 (string expected)", 2)
		end
		local real = realof(object)
		local state = scriptable[real]
		if state == nil then
			state = {}
			scriptable[real] = state
		end
		state[property] = flag == true
		installhook(object)
	end, "set_scriptable")
end
