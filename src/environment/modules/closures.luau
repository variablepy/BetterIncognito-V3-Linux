local originalload = nil

pcall(function()
	originalload = loadstring
end)

local wrapper = nil
local nativechecked = false
local nativeavailable = false
local hostfolder = nil
local slotnames = { "lcode1", "lcode2", "lcode3", "lcode4" }
local slots = {}
local slotcursor = 0

local function adoptenv(chunk)
	if type(chunk) == "function" then
		pcall(setfenv, chunk, bi.realenv)
	end
	return chunk
end

local function nativeload()
	if nativechecked then
		if nativeavailable then
			return originalload
		end
		return nil
	end
	nativechecked = true
	local loader = originalload
	if type(loader) ~= "function" or loader == wrapper then
		return nil
	end
	local ok, chunk = pcall(loader, "return 1")
	nativeavailable = ok and type(chunk) == "function"
	if nativeavailable then
		return loader
	end
	return nil
end

local function trynative(source, chunkname)
	local loader = nativeload()
	if loader == nil then
		return nil
	end
	local ok, chunk, message = pcall(loader, source, chunkname)
	if ok and type(chunk) == "function" then
		return adoptenv(chunk)
	end
	if ok then
		return nil, message or "loadstring failed"
	end
	return nil
end

local function coregui()
	local ok, service = pcall(function()
		return game:GetService("CoreGui")
	end)
	if ok then
		return service
	end
	return nil
end

local function host()
	if hostfolder ~= nil then
		return hostfolder
	end
	local service = coregui()
	if service == nil then
		return nil
	end
	local ok, found = pcall(function()
		return service:FindFirstChild("bihost")
	end)
	if ok and found ~= nil then
		hostfolder = found
		return hostfolder
	end
	local okmake, made = pcall(function()
		local folder = Instance.new("Folder")
		folder.Name = "bihost"
		folder.Parent = service
		return folder
	end)
	if okmake then
		hostfolder = made
		return hostfolder
	end
	return nil
end

local function ensureslots(folder)
	if #slots > 0 then
		return
	end
	for index = 1, #slotnames do
		local name = slotnames[index]
		local found = folder:FindFirstChild(name)
		if found ~= nil and found.ClassName ~= "ModuleScript" then
			pcall(function()
				found:Destroy()
			end)
			found = nil
		end
		if found == nil then
			found = Instance.new("ModuleScript")
			found.Name = name
			found.Parent = folder
		end
		slots[index] = found
	end
end

local function mailchunk(source, chunkname)
	local folder = host()
	if folder == nil then
		return nil, "the compile host is unavailable"
	end
	ensureslots(folder)
	slotcursor = (slotcursor % #slots) + 1
	local slot = slots[slotcursor]
	local body, code = bi.httpPost("/chunk?c=" .. slot.Name, source, 8)
	if code == 200 then
		local ok, chunk = pcall(require, slot)
		if ok and type(chunk) == "function" then
			return adoptenv(chunk)
		end
		return nil, tostring(chunk)
	end
	return nil, body or ("the compile service failed: " .. tostring(code))
end

bi.addfunc("loadstring", function(source, chunkname)
	if type(source) ~= "string" then
		return nil, "invalid argument #1 to 'loadstring' (string expected)"
	end
	if source == "" then
		return adoptenv(function() end)
	end
	local chunk = trynative(source, chunkname)
	if chunk ~= nil then
		return chunk
	end
	local fallback, problem = mailchunk(source, chunkname)
	if type(fallback) == "function" then
		return fallback
	end
	return nil, problem or "loadstring is not available in this context"
end)

wrapper = rawget(bi.store, "loadstring")
