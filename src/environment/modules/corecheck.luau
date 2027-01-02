do
	local coregui = bi.rawgame:GetService("CoreGui")
	local corepackages = bi.rawgame:FindService("CorePackages")
	local robloxgui = nil
	if coregui ~= nil then
		local ok, child = pcall(function()
			return coregui:FindFirstChild("RobloxGui")
		end)
		if ok then
			robloxgui = child
		end
	end
	local coreset = setmetatable({}, { __mode = "k" })

	local function collect(service)
		if service == nil then
			return
		end
		local ok, list = pcall(function()
			return service:GetDescendants()
		end)
		if not ok or type(list) ~= "table" then
			return
		end
		for _, inst in ipairs(list) do
			local good, kind = pcall(function()
				return inst.ClassName
			end)
			if good and type(kind) == "string" and (kind == "ModuleScript" or kind == "LocalScript" or kind == "Script" or kind == "CoreScript") then
				coreset[inst] = true
			end
		end
	end

	collect(coregui)
	collect(corepackages)

	local function iscorescript(target)
		if target == nil then
			return false
		end
		if typeof(target) ~= "Instance" then
			return false
		end
		local real = bi.unwrap(target)
		if typeof(real) ~= "Instance" then
			return false
		end
		local good, kind = pcall(function()
			return real.ClassName
		end)
		if not good or type(kind) ~= "string" then
			return false
		end
		if kind ~= "ModuleScript" and kind ~= "LocalScript" and kind ~= "Script" and kind ~= "CoreScript" then
			return false
		end
		if kind == "CoreScript" then
			return true
		end
		local ok, inside = pcall(function()
			if robloxgui ~= nil and real:IsDescendantOf(robloxgui) then
				return true
			end
			if corepackages ~= nil and real:IsDescendantOf(corepackages) then
				return true
			end
			return false
		end)
		if ok and inside == true then
			return true
		end
		return coreset[real] == true and (function()
			local within = pcall(function()
				return coregui ~= nil and real:IsDescendantOf(coregui) and (robloxgui == nil or not real:IsDescendantOf(robloxgui))
			end)
			return within
		end)() == true
	end

	bi.addfunc("iscorescript", iscorescript, "is_core_script")
end
