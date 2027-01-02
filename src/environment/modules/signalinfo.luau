do
	local arguments = {
		Touched = { { Name = "otherPart", Type = "Instance" } },
		TouchEnded = { { Name = "otherPart", Type = "Instance" } },
		ChildAdded = { { Name = "child", Type = "Instance" } },
		ChildRemoved = { { Name = "child", Type = "Instance" } },
		DescendantAdded = { { Name = "descendant", Type = "Instance" } },
		DescendantRemoving = { { Name = "descendant", Type = "Instance" } },
		AncestryChanged = { { Name = "child", Type = "Instance" }, { Name = "parent", Type = "Instance" } },
		Changed = { { Name = "property", Type = "string" } },
		Destroying = {},
		InputBegan = { { Name = "input", Type = "InputObject" }, { Name = "gameProcessedEvent", Type = "bool" } },
		InputChanged = { { Name = "input", Type = "InputObject" }, { Name = "gameProcessedEvent", Type = "bool" } },
		InputEnded = { { Name = "input", Type = "InputObject" }, { Name = "gameProcessedEvent", Type = "bool" } },
		CharacterAdded = { { Name = "character", Type = "Model" } },
		CharacterRemoving = { { Name = "character", Type = "Model" } },
		CharacterAppearanceLoaded = { { Name = "character", Type = "Model" } },
		Died = { { Name = "humanoid", Type = "Humanoid" } },
		HealthChanged = { { Name = "health", Type = "number" } },
		StateChanged = { { Name = "oldState", Type = "Enum.HumanoidStateType" }, { Name = "newState", Type = "Enum.HumanoidStateType" } },
		Kill = {},
		Completed = { { Name = "status", Type = "Enum.AssetFetchStatus" } },
		Finished = { { Name = "status", Type = "Enum.AssetFetchStatus" } },
		MouseButton1Click = {},
		MouseButton1Down = { { Name = "x", Type = "number" }, { Name = "y", Type = "number" } },
		MouseButton1Up = { { Name = "x", Type = "number" }, { Name = "y", Type = "number" } },
		MouseButton2Click = {},
		MouseButton2Down = { { Name = "x", Type = "number" }, { Name = "y", Type = "number" } },
		MouseButton2Up = { { Name = "x", Type = "number" }, { Name = "y", Type = "number" } },
		Activated = { { Name = "input", Type = "InputObject" }, { Name = "clickCount", Type = "number" } },
		Triggered = { { Name = "input", Type = "InputObject" }, { Name = "clickCount", Type = "number" } },
		PlayerAdded = { { Name = "player", Type = "Player" } },
		PlayerRemoving = { { Name = "player", Type = "Player" } },
		ValueChanged = { { Name = "value", Type = "any" } },
		OnServerEvent = { { Name = "player", Type = "Player" } },
		OnClientEvent = {},
		PromptButtonPressed = { { Name = "player", Type = "Player" } },
	}

	local eventnames = {
		"Touched",
		"TouchEnded",
		"ChildAdded",
		"ChildRemoved",
		"DescendantAdded",
		"DescendantRemoving",
		"AncestryChanged",
		"Changed",
		"Destroying",
		"InputBegan",
		"InputChanged",
		"InputEnded",
		"CharacterAdded",
		"CharacterRemoving",
		"CharacterAppearanceLoaded",
		"Died",
		"HealthChanged",
		"StateChanged",
		"Kill",
		"Completed",
		"Finished",
		"MouseButton1Click",
		"MouseButton1Down",
		"MouseButton1Up",
		"MouseButton2Click",
		"MouseButton2Down",
		"MouseButton2Up",
		"Activated",
		"Triggered",
		"PlayerAdded",
		"PlayerRemoving",
		"ValueChanged",
		"OnServerEvent",
		"OnClientEvent",
		"PromptButtonPressed",
	}

	local whitelist = {
		{ Parent = "Player", Event = "Kill" },
		{ Parent = "Player", Event = "CharacterAdded" },
		{ Parent = "Player", Event = "CharacterRemoving" },
		{ Parent = "Humanoid", Event = "Died" },
		{ Parent = "BasePart", Event = "Touched" },
		{ Parent = "BasePart", Event = "TouchEnded" },
		{ Parent = "Instance", Event = "ChildAdded" },
		{ Parent = "Instance", Event = "ChildRemoved" },
		{ Parent = "Instance", Event = "DescendantAdded" },
		{ Parent = "Instance", Event = "DescendantRemoving" },
		{ Parent = "Instance", Event = "AncestryChanged" },
		{ Parent = "Instance", Event = "Destroying" },
		{ Parent = "Instance", Event = "Changed" },
		{ Parent = "UserInputService", Event = "InputBegan" },
		{ Parent = "UserInputService", Event = "InputChanged" },
		{ Parent = "UserInputService", Event = "InputEnded" },
		{ Parent = "RemoteEvent", Event = "OnServerEvent" },
		{ Parent = "RemoteEvent", Event = "OnClientEvent" },
		{ Parent = "ClickDetector", Event = "MouseClick" },
		{ Parent = "ClickDetector", Event = "RightMouseClick" },
		{ Parent = "ProximityPrompt", Event = "Triggered" },
		{ Parent = "ProximityPrompt", Event = "TriggerEnded" },
		{ Parent = "BindableEvent", Event = "Event" },
		{ Parent = "ValueBase", Event = "Changed" },
		{ Parent = "Tool", Event = "Activated" },
		{ Parent = "Tool", Event = "Deactivated" },
		{ Parent = "GuiButton", Event = "Activated" },
		{ Parent = "GuiButton", Event = "MouseButton1Click" },
		{ Parent = "GuiButton", Event = "MouseButton2Click" },
		{ Parent = "TextBox", Event = "FocusLost" },
	}

	local function identify(signal)
		local ok, text = pcall(tostring, signal)
		if ok and type(text) == "string" then
			for name in pairs(arguments) do
				if text == name or string.find(text, name, 1, true) then
					return name
				end
			end
		end
		local found
		local function check(instance)
			if found or typeof(instance) ~= "Instance" then
				return
			end
			for _, name in ipairs(eventnames) do
				local success, value = pcall(function()
					return instance[name]
				end)
				if success and typeof(value) == "RBXScriptSignal" and rawequal(value, signal) then
					found = name
					return
				end
			end
		end
		pcall(function()
			local g = game
			check(workspace)
			for _, class in ipairs({ "Workspace", "Players", "UserInputService", "RunService", "ReplicatedStorage", "Lighting" }) do
				local service = g:GetService(class)
				check(service)
			end
			for _, instance in ipairs(g:GetDescendants()) do
				check(instance)
				if found then
					break
				end
			end
		end)
		if not found then
			pcall(function()
				for _, instance in ipairs(getnilinstances()) do
					check(instance)
					if found then
						break
					end
				end
			end)
		end
		return found
	end

	local function copyargs(name)
		local source = arguments[name]
		local result = {}
		if source ~= nil then
			for index = 1, #source do
				local entry = source[index]
				result[index] = { Name = entry.Name, Type = entry.Type }
			end
		end
		return result
	end

	bi.addfunc("getsignalarguments", function(signal)
		local name = identify(signal)
		local info = copyargs(name)
		local types = {}
		for index = 1, #info do
			types[index] = info[index].Type
		end
		return types
	end, "get_signal_arguments")

	bi.addfunc("getsignalargumentsinfo", function(signal)
		return copyargs(identify(signal))
	end, "get_signal_arguments_info")

	bi.addfunc("getsignalwhitelist", function()
		local result = {}
		for index = 1, #whitelist do
			local entry = whitelist[index]
			result[index] = { Parent = entry.Parent, Event = entry.Event }
		end
		return result
	end, "get_signal_whitelist")
end
