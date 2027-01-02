local nativeserviceproxy = bi.serviceproxy
local entries = {}
local wrappers = setmetatable({}, { __mode = "k" })

local function removeentry(name)
	local index = 1
	while index <= #entries do
		if entries[index]["Name"] == name then
			table.remove(entries, index)
		else
			index = index + 1
		end
	end
end

local function getrendersteppedlist()
	local list = {}
	for index = 1, #entries do
		local entry = entries[index]
		list[index] = {
			["Name"] = entry["Name"],
			["Function"] = entry["Function"],
			["Priority"] = entry["Priority"],
		}
	end
	return list
end

local function wraprunservice(proxy)
	local cached = wrappers[proxy]
	if cached ~= nil then
		return cached
	end
	local wrapper = setmetatable({}, {
		__index = function(_, key)
			if key == "BindToRenderStep" then
				return function(_, name, priority, callback)
					local method = proxy[key]
					method(proxy, name, priority, callback)
					removeentry(name)
					entries[#entries + 1] = {
						["Name"] = name,
						["Function"] = callback,
						["Priority"] = priority,
					}
				end
			end
			if key == "UnbindFromRenderStep" then
				return function(_, name)
					local method = proxy[key]
					method(proxy, name)
					removeentry(name)
				end
			end
			local value = proxy[key]
			if type(value) == "function" then
				return function(_, ...)
					return value(proxy, ...)
				end
			end
			return value
		end,
		__newindex = function(_, key, value)
			proxy[key] = value
		end,
		__tostring = function()
			return tostring(proxy)
		end,
		__metatable = "Protected RunService",
	})
	wrappers[proxy] = wrapper
	return wrapper
end

bi.serviceproxy = function(name, real, ...)
	local result = nativeserviceproxy(name, real, ...)
	if result == nil then
		return nil
	end
	if name == "RunService" then
		return wraprunservice(result)
	end
	return result
end

bi.addfunc("getrendersteppedlist", getrendersteppedlist)
