local running = coroutine.running
local nativetypeof = typeof
local nativetask = task

local identities = setmetatable({}, { __mode = "k" })
local owners = setmetatable({}, { __mode = "k" })
local parallel = setmetatable({}, { __mode = "k" })
local knownthreads = setmetatable({}, { __mode = "k" })

local function registerthread(value)
	if nativetypeof(value) == "thread" then
		knownthreads[value] = true
	end
end

local function registerthreads(values)
	for index = 1, values.n do
		registerthread(values[index])
	end
end

local coregui = bi.rawgame:GetService("CoreGui")
local corepackages = bi.rawgame:FindService("CorePackages")

local function identityof(thread)
	local value = identities[thread]
	if value ~= nil then
		return value
	end
	if owners[thread] then
		return 8
	end
	return 8
end

local function currentidentity()
	return identityof(running())
end

bi.getidentity = currentidentity

local root = running()
if root ~= nil then
	owners[root] = true
	identities[root] = 8
	knownthreads[root] = true
end

local nativeprintidentity = rawget(bi.realenv, "printidentity")
if type(nativeprintidentity) ~= "function" then
	local ok, value = pcall(function()
		return bi.realenv.printidentity
	end)
	if ok then
		nativeprintidentity = value
	end
end

local nativeprint = rawget(bi.realenv, "print") or print

local function printidentity(prefix)
	local message = "Current identity is " .. tostring(currentidentity())
	if prefix ~= nil then
		message = tostring(prefix) .. " " .. message
	end
	local logged = pcall(function()
		local logservice = bi.rawgame:GetService("LogService")
		logservice:Info(message)
	end)
	if type(nativeprint) == "function" then
		nativeprint(message)
	end
end

if type(nativeprintidentity) == "function" and type(bi.registercfunction) == "function" then
	bi.registercfunction(printidentity, nativeprintidentity, "[C]")
end

bi.printidentity = printidentity
bi.fakecfunctions = bi.fakecfunctions or setmetatable({}, { __mode = "k" })
bi.fakecfunctions[printidentity] = true

rawset(bi.realenv, "printidentity", printidentity)
bi.store.printidentity = printidentity

local nativesetfenv = setfenv
local function setfenv(target, env)
	if type(target) == "function" and bi.fakecfunctions[target] then
		error("cannot change the environment of a C function", 2)
	end
	if type(target) == "number" and target >= 1 then
		return nativesetfenv(target + 1, env)
	end
	return nativesetfenv(target, env)
end

rawset(bi.realenv, "setfenv", setfenv)
bi.store.setfenv = setfenv

function bi.identityblocked(real, key)
	local identity = currentidentity()
	if identity >= 8 then
		return false
	end
	if identity <= 2 and nativetypeof(real) == "Instance" then
		if real == coregui or real == corepackages then
			return true
		end
		local ok, inside = pcall(function()
			if coregui ~= nil and real:IsDescendantOf(coregui) then
				return true
			end
			if corepackages ~= nil and real:IsDescendantOf(corepackages) then
				return true
			end
			return false
		end)
		if ok and inside then
			return true
		end
	end
	if key == "TexturePack" or key == "RobloxLocked" then
		return true
	end
	return false
end

local function deniedservice(name)
	if type(name) ~= "string" then
		return false
	end
	return currentidentity() < 8 and (name == "CoreGui" or name == "CorePackages")
end

local function hiddenservice(name)
	if type(name) ~= "string" then
		return false
	end
	return currentidentity() <= 2 and (name == "VirtualInputManager" or name == "VirtualUser")
end

local nativeserviceproxy = bi.serviceproxy
bi.serviceproxy = function(name, real, ...)
	if deniedservice(name) then
		error("This service is not accessible at the current identity", 2)
	end
	if hiddenservice(name) then
		return nil
	end
	return nativeserviceproxy(name, real, ...)
end

bi.addfunc("getthreadidentity", function()
	return currentidentity()
end, "get_identity", "get_thread_context", "get_thread_identity", "getidentity", "getthreadcontext")

bi.addfunc("setthreadidentity", function(identity)
	if type(identity) ~= "number" then
		error("invalid argument #1 to 'setthreadidentity' (number expected)", 2)
	end
	identities[running()] = identity
end, "set_identity", "set_thread_context", "set_thread_identity", "setidentity", "setthreadcontext")

bi.addfunc("checkcaller", function()
	return owners[running()] == true and (bi.gamedepth or 0) == 0
end, "check_caller")

bi.addfunc("isexecutorthread", function(thread)
	if type(thread) ~= "thread" then
		error("invalid argument #1 to 'isexecutorthread' (thread expected)", 2)
	end
	return owners[thread] == true
end)

local tasktable = {}

local function wrapspawn(native)
	return function(fn, ...)
		if type(fn) ~= "function" then
			return native(fn, ...)
		end
		local inherited = currentidentity()
		local executor = owners[running()] == true
		local args = table.pack(...)
		local result = table.pack(native(function()
			local thread = running()
			knownthreads[thread] = true
			if executor then
				owners[thread] = true
			end
			identities[thread] = inherited
			return fn(table.unpack(args, 1, args.n))
		end))
		registerthreads(result)
		return table.unpack(result, 1, result.n)
	end
end

for _, key in ipairs({ "wait", "cancel", "spawn", "defer", "delay", "desynchronize", "synchronize" }) do
	if tasktable[key] == nil and nativetask[key] ~= nil then
		tasktable[key] = nativetask[key]
	end
end
tasktable.spawn = wrapspawn(nativetask.spawn)
tasktable.defer = wrapspawn(nativetask.defer)

tasktable.delay = function(delaytime, fn, ...)
	if type(fn) ~= "function" then
		return nativetask.delay(delaytime, fn, ...)
	end
	local inherited = currentidentity()
	local executor = owners[running()] == true
	local args = table.pack(...)
	local result = table.pack(nativetask.delay(delaytime, function()
		local thread = running()
		knownthreads[thread] = true
		if executor then
			owners[thread] = true
		end
		identities[thread] = inherited
		return fn(table.unpack(args, 1, args.n))
	end))
	registerthreads(result)
	return table.unpack(result, 1, result.n)
end

if nativetask.desynchronize ~= nil then
	tasktable.desynchronize = function(...)
		local values = table.pack(nativetask.desynchronize(...))
		parallel[running()] = true
		return table.unpack(values, 1, values.n)
	end
end

if nativetask.synchronize ~= nil then
	tasktable.synchronize = function(...)
		local values = table.pack(nativetask.synchronize(...))
		parallel[running()] = false
		return table.unpack(values, 1, values.n)
	end
end

bi.addfunc("getallthreads", function()
	local current = running()
	if current ~= nil then
		knownthreads[current] = true
	end
	local list = {}
	for thread in pairs(knownthreads) do
		if nativetypeof(thread) == "thread" then
			list[#list + 1] = thread
		end
	end
	return list
end, "get_all_threads")

bi.addfunc("task", tasktable)
