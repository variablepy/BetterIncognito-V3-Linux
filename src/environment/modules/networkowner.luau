local players = bi.rawgame:GetService("Players")

bi.addfunc("isnetworkowner", function(part)
	if typeof(part) ~= "Instance" then
		error("invalid argument #1 to 'isnetworkowner' (BasePart expected, got " .. typeof(part) .. ")", 2)
	end
	local real = bi.unwrap(part)
	if typeof(real) ~= "Instance" or not real:IsA("BasePart") then
		error("invalid argument #1 to 'isnetworkowner' (BasePart expected, got " .. typeof(part) .. ")", 2)
	end
	if real:IsA("Terrain") then
		return false
	end
	local player = players.LocalPlayer
	if player == nil then
		return false
	end
	local character = player.Character
	if character == nil then
		return false
	end
	local ok, owned = pcall(function()
		return real == character or real:IsDescendantOf(character)
	end)
	return ok and owned == true
end, "is_network_owner")
