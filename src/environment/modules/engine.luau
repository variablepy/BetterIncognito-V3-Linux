local fpscap = 0

local nativegetfflag = rawget(bi.realenv, "getfflag")
local nativesetfflag = rawget(bi.realenv, "setfflag")

local fflags = {
	MaxFrameBufferSize = "1024",
	TaskSchedulerTargetFps = "60",
	HandleAltEnterFullscreenManually = "false",
	DebugGraphicsPreferD3D11 = "false",
	DebugGraphicsPreferVulkan = "false",
}

local function readnativeflag(name)
	if type(nativegetfflag) == "function" then
		local ok, value = pcall(nativegetfflag, name)
		if ok and type(value) == "string" then
			return value
		end
	end
	local globalsettings = rawget(bi.realenv, "GlobalSettings")
	if type(globalsettings) ~= "function" then
		return nil
	end
	local ok, settings = pcall(globalsettings)
	if not ok or settings == nil then
		return nil
	end
	local okflag, value = pcall(function()
		return settings:GetFFlag(name)
	end)
	if not okflag or value == nil then
		return nil
	end
	return tostring(value)
end

bi.addfunc("getfflag", function(flag)
	if type(flag) ~= "string" then
		error("invalid argument #1 to 'getfflag' (string expected)", 2)
	end
	local stored = fflags[flag]
	if stored ~= nil then
		return stored
	end
	return readnativeflag(flag)
end, "get_fflag")

bi.addfunc("setfflag", function(flag, value)
	if type(flag) ~= "string" then
		error("invalid argument #1 to 'setfflag' (string expected)", 2)
	end
	if type(value) ~= "string" then
		error("invalid argument #2 to 'setfflag' (string expected)", 2)
	end
	fflags[flag] = value
	if type(nativesetfflag) == "function" then
		pcall(nativesetfflag, flag, value)
	end
end, "set_fflag")

bi.addfunc("setfpscap", function(fps)
	if type(fps) ~= "number" or fps ~= fps or fps < 0 or fps >= math.huge then
		error("invalid argument #1 to 'setfpscap' (non-negative number expected)", 2)
	end
	bi.bridgePost("setfpscap", { fps = fps })
end, "set_fps_cap")

bi.addfunc("getfpscap", function()
	return tonumber(bi.bridgePost("getfpscap")) or 0
end, "get_fps_cap")

