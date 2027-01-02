local gamev = bi.rawgame
local vim = gamev:FindService("VirtualInputManager") or gamev:GetService("VirtualInputManager")
local uis = gamev:GetService("UserInputService")

local function mousemoveabs(x, y)
	x = tonumber(x) or 0
	y = tonumber(y) or 0
	vim:SendMouseMoveEvent(x, y, nil)
end

local function mousemoverel(dx, dy)
	dx = tonumber(dx) or 0
	dy = tonumber(dy) or 0
	local pos = uis:GetMouseLocation()
	mousemoveabs(pos.X + dx, pos.Y + dy)
end

local function mousescroll(delta)
	delta = tonumber(delta) or 0
	if delta == 0 then
		return
	end
	local pos = uis:GetMouseLocation()
	vim:SendMouseWheelEvent(pos.X, pos.Y, delta > 0, nil)
end

bi.addfunc("mousemoveabs", mousemoveabs, "mouse_move_abs")
bi.addfunc("mousemoverel", mousemoverel, "mouse_move_rel")
bi.addfunc("mousescroll", mousescroll, "mouse_scroll")
