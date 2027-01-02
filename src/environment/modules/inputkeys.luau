do
	local vim = nil

	local keymap = {
		[0x08] = "Backspace", [0x09] = "Tab", [0x0D] = "Return", [0x10] = "LeftShift",
		[0x11] = "LeftControl", [0x12] = "LeftAlt", [0x13] = "Pause", [0x1B] = "Escape",
		[0x20] = "Space", [0x21] = "PageUp", [0x22] = "PageDown", [0x23] = "End",
		[0x24] = "Home", [0x25] = "Left", [0x26] = "Up", [0x27] = "Right",
		[0x28] = "Down", [0x2D] = "Insert", [0x2E] = "Delete",
		[0x30] = "Zero", [0x31] = "One", [0x32] = "Two", [0x33] = "Three",
		[0x34] = "Four", [0x35] = "Five", [0x36] = "Six", [0x37] = "Seven",
		[0x38] = "Eight", [0x39] = "Nine",
		[0x41] = "A", [0x42] = "B", [0x43] = "C", [0x44] = "D", [0x45] = "E",
		[0x46] = "F", [0x47] = "G", [0x48] = "H", [0x49] = "I", [0x4A] = "J",
		[0x4B] = "K", [0x4C] = "L", [0x4D] = "M", [0x4E] = "N", [0x4F] = "O",
		[0x50] = "P", [0x51] = "Q", [0x52] = "R", [0x53] = "S", [0x54] = "T",
		[0x55] = "U", [0x56] = "V", [0x57] = "W", [0x58] = "X", [0x59] = "Y",
		[0x5A] = "Z", [0x5B] = "LeftSuper", [0x5C] = "RightSuper", [0x5D] = "Menu",
		[0x60] = "KeypadZero", [0x61] = "KeypadOne", [0x62] = "KeypadTwo",
		[0x63] = "KeypadThree", [0x64] = "KeypadFour", [0x65] = "KeypadFive",
		[0x66] = "KeypadSix", [0x67] = "KeypadSeven", [0x68] = "KeypadEight",
		[0x69] = "KeypadNine", [0x6A] = "KeypadMultiply", [0x6B] = "KeypadPlus",
		[0x6D] = "KeypadMinus", [0x6E] = "KeypadDecimal", [0x6F] = "KeypadDivide",
		[0x70] = "F1", [0x71] = "F2", [0x72] = "F3", [0x73] = "F4",
		[0x74] = "F5", [0x75] = "F6", [0x76] = "F7", [0x77] = "F8",
		[0x78] = "F9", [0x79] = "F10", [0x7A] = "F11", [0x7B] = "F12",
		[0x7C] = "F13", [0x7D] = "F14", [0x7E] = "F15", [0x7F] = "F16",
		[0x80] = "F17", [0x81] = "F18", [0x82] = "F19", [0x83] = "F20",
		[0x84] = "F21", [0x85] = "F22", [0x86] = "F23", [0x87] = "F24",
		[0x90] = "NumLock", [0x91] = "ScrollLock",
		[0xBA] = "Semicolon", [0xBB] = "Equals", [0xBC] = "Comma", [0xBD] = "Minus",
		[0xBE] = "Period", [0xBF] = "Slash", [0xC0] = "Backquote",
		[0xDB] = "LeftBracket", [0xDC] = "Backslash", [0xDD] = "RightBracket",
		[0xDE] = "Quote",
	}

	local function getvim()
		if vim ~= nil then
			return vim
		end
		if bi.rawgame == nil then
			return nil
		end
		local ok, service = pcall(bi.rawgame.GetService, bi.rawgame, "VirtualInputManager")
		if ok and service ~= nil then
			vim = service
			return vim
		end
		ok, service = pcall(bi.rawgame.FindService, bi.rawgame, "VirtualInputManager")
		if ok and service ~= nil then
			vim = service
			return vim
		end
		return nil
	end

	local function tokeycode(key)
		if typeof(key) == "EnumItem" then
			return key
		end
		assert(type(key) == "number", "key code must be a number")
		local name = keymap[key]
		if name ~= nil then
			local ok, code = pcall(function()
				return Enum.KeyCode[name]
			end)
			if ok and code ~= nil then
				return code
			end
		end
		local ok, code = pcall(function()
			return Enum.KeyCode:FromValue(key)
		end)
		if ok and code ~= nil then
			return code
		end
		error("invalid key code: " .. tostring(key), 3)
	end

	local function send(key, held)
		local service = getvim()
		assert(service ~= nil, "VirtualInputManager is unavailable")
		service:SendKeyEvent(held, tokeycode(key), false, bi.rawgame)
	end

	local function keypress(key)
		send(key, true)
	end

	local function keyrelease(key)
		send(key, false)
	end

	local function keyclick(key)
		send(key, true)
		task.wait()
		send(key, false)
	end

	bi.addfunc("keypress", keypress, "key_press")
	bi.addfunc("keyrelease", keyrelease, "key_release")
	bi.addfunc("keyclick", keyclick, "key_click", "key_tap", "keytap")
end
