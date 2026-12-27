local hiddenstores = setmetatable({}, { __mode = "k" })

local hiddenaliases = {
	size_xml = "Size",
	heat_xml = "Heat",
	shape_xml = "Shape",
	color_xml = "Color",
}

local propertynames = {
	"Name", "ClassName", "Parent", "Archivable",
	"Size", "Position", "CFrame", "Orientation", "Rotation", "Transparency",
	"Reflectance", "Color", "BrickColor", "Material", "MaterialVariant",
	"Anchored", "CanCollide", "CanTouch", "CanQuery", "Massless", "CastShadow",
	"Shape", "Velocity", "AssemblyLinearVelocity", "AssemblyAngularVelocity",
	"RootPriority", "CollisionGroup", "CustomPhysicalProperties", "Locked",
	"BackSurface", "BottomSurface", "FrontSurface", "LeftSurface",
	"RightSurface", "TopSurface", "TextureID", "Texture", "MeshId",
	"Heat", "SecondaryColor", "TimeScale", "Enabled", "Brightness",
	"LightColor", "LightEmission", "LightInfluence", "Range", "Angle",
	"Shadows", "Color1", "Color2", "Value", "MaxValue", "MinValue",
	"Adornee", "AlwaysOnTop", "Active", "WalkSpeed", "JumpPower",
	"JumpHeight", "Health", "MaxHealth", "DisplayName", "UserId",
	"Character", "Team", "TeamColor", "CameraType", "FieldOfView",
	"Image", "ImageColor3", "ImageTransparency", "ScaleType", "Text",
	"TextColor3", "Font", "TextSize", "TextScaled", "TextWrapped",
	"Visible", "ZIndex", "BackgroundColor3", "BackgroundTransparency",
	"BorderSizePixel", "AbsoluteSize", "AbsolutePosition", "TextTransparency",
	"PlaceholderText", "ClearTextOnFocus", "MultiLine", "TextEditable",
	"RichText", "TextXAlignment", "TextYAlignment", "ContentText",
	"DisplayOrder", "IgnoreGuiInset", "ResetOnSpawn", "Modal",
	"SoundId", "Volume", "PlaybackSpeed", "Looped", "Playing", "TimePosition",
	"Pitch", "RollOffMode", "MaxDistance", "MinDistance", "Speed", "Lifetime",
	"Rate", "EmissionDirection", "Acceleration", "Drag", "TextureId",
}

local function realinstance(object)
	if typeof(object) ~= "Instance" then
		error("invalid argument #1 (Instance expected)", 3)
	end
	local real = bi.unwrap(object)
	return real or object
end

local function saferead(real, name)
	local ok, value = pcall(function()
		return real[name]
	end)
	if ok then
		return true, value
	end
	return false, nil
end

local function safevalue(value)
	local ok, protected = pcall(bi.protect, value)
	if ok then
		return true, protected
	end
	return false, nil
end

local function getproperty(real, name)
	local stored = hiddenstores[real]
	if stored ~= nil and stored[name] ~= nil then
		local good, protected = safevalue(stored[name])
		if good then
			return protected, true
		end
	end
	local ok, value = saferead(real, name)
	if ok then
		local good, protected = safevalue(value)
		if good then
			return protected, true
		end
		return nil, false
	end
	local alias = hiddenaliases[name]
	if alias ~= nil then
		ok, value = saferead(real, alias)
		if ok then
			local good, protected = safevalue(value)
			if good then
				return protected, true
			end
		end
	end
	return nil, false
end

local function hiddenproperties(real)
	local result = {}
	local ok, size = saferead(real, "Size")
	if ok then
		local good, protected = safevalue(size)
		if good then
			result.size_xml = protected
		end
	end
	ok, size = saferead(real, "Heat")
	if ok then
		local good, protected = safevalue(size)
		if good then
			result.heat_xml = protected
		end
	end
	for name in pairs(result) do
		if saferead(real, name) then
			result[name] = nil
		end
	end
	local stored = hiddenstores[real]
	if stored ~= nil then
		for name, value in pairs(stored) do
			result[name] = value
		end
	end
	return result
end

bi.addfunc("gethiddenproperty", function(object, property)
	if type(property) ~= "string" then
		error("invalid argument #2 (string expected)", 2)
	end
	local real = realinstance(object)
	local value, ok = getproperty(real, property)
	if not ok then
		return nil, false
	end
	return value, true
end, "get_hidden_property")

bi.addfunc("sethiddenproperty", function(object, property, value)
	if type(property) ~= "string" then
		error("invalid argument #2 (string expected)", 2)
	end
	local real = realinstance(object)
	local unwrapped = bi.unwrap(value)
	local alias = hiddenaliases[property]
	local wrote = false
	if alias ~= nil then
		wrote = pcall(function()
			real[alias] = unwrapped
		end)
	end
	if not wrote then
		wrote = pcall(function()
			real[property] = unwrapped
		end)
	end
	if wrote then
		return true
	end
	local stored = hiddenstores[real]
	if stored == nil then
		stored = {}
		hiddenstores[real] = stored
	end
	stored[property] = value
	return true
end, "set_hidden_property")

bi.addfunc("gethiddenproperties", function(object)
	local real = realinstance(object)
	return hiddenproperties(real)
end, "get_hidden_properties")

bi.addfunc("getproperties", function(object)
	local real = realinstance(object)
	local result = {}
	for _, name in ipairs(propertynames) do
		local ok, value = saferead(real, name)
		if ok then
			local good, protected = safevalue(value)
			if good then
				result[name] = protected
			end
		end
	end
	for name, value in pairs(hiddenproperties(real)) do
		result[name] = value
	end
	return result
end, "get_properties")
