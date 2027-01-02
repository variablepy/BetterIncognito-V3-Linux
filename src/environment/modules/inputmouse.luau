do
	local vim = nil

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

	local function getpos()
		local ok, ws = pcall(bi.rawgame.GetService, bi.rawgame, "Workspace")
		if ok and ws ~= nil then
			local cam = ws.CurrentCamera
			if cam ~= nil then
				local size = cam.ViewportSize
				if size ~= nil and size.X > 0 and size.Y > 0 then
					return size.X * 0.5, size.Y * 0.5
				end
			end
		end
		local okui, uis = pcall(bi.rawgame.GetService, bi.rawgame, "UserInputService")
		if okui and uis ~= nil then
			local okpos, pos = pcall(uis.GetMouseLocation, uis)
			if okpos and pos ~= nil then
				return pos.X, pos.Y
			end
		end
		return 0, 0
	end

	local function send(button, down)
		local service = getvim()
		assert(service ~= nil, "VirtualInputManager is unavailable")
		local x, y = getpos()
		local code = if button == 1 then 0 else 1
		service:SendMouseButtonEvent(x, y, code, down, bi.rawgame, 1)
	end

	local function mouse1press()
		send(1, true)
	end

	local function mouse1release()
		send(1, false)
	end

	local function mouse1click()
		send(1, true)
		task.wait()
		send(1, false)
	end

	local function mouse2press()
		send(2, true)
	end

	local function mouse2release()
		send(2, false)
	end

	local function mouse2click()
		send(2, true)
		task.wait()
		send(2, false)
	end

	bi.addfunc("mouse1click", mouse1click, "mouse1_click")
	bi.addfunc("mouse1press", mouse1press, "mouse1_press")
	bi.addfunc("mouse1release", mouse1release, "mouse1_release")
	bi.addfunc("mouse2click", mouse2click, "mouse2_click")
	bi.addfunc("mouse2press", mouse2press, "mouse2_press")
	bi.addfunc("mouse2release", mouse2release, "mouse2_release")
end
