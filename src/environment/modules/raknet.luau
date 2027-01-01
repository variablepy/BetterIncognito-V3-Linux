local raknetlib = {}
local sendhooks = {}
local receivehooks = {}
local pollbusy = false
local everused = false
local lastpoll = -10
local connected = true
local packetmethods = {}
local packetmeta = { __index = packetmethods }

function packetmethods:Block()
	self.Blocked = true
end

local function readraw(data, name)
	local kind = typeof(data)
	if kind == "buffer" then
		return buffer.tostring(data)
	end
	if type(data) == "string" then
		return data
	end
	error("raknet." .. name .. ": expected string or buffer, got " .. tostring(kind), 3)
end

local function makepacket(raw, packetid, event)
	local asbuffer = buffer.fromstring(raw)
	local bytes = table.create(#raw)
	for index = 1, #raw do
		bytes[index] = string.byte(raw, index)
	end
	local id = tonumber(packetid)
	if id == nil then
		id = #raw > 0 and string.byte(raw, 1) or 0
	end
	local priority = 0
	local reliability = 0
	if type(event) == "table" then
		priority = tonumber(event.priority) or 0
		reliability = tonumber(event.reliability) or 0
	end
	local packet = {
		PacketId = id,
		Id = id,
		Size = #raw,
		AsString = raw,
		AsBuffer = asbuffer,
		Data = asbuffer,
		AsArray = bytes,
		Priority = priority,
		Reliability = reliability,
		Blocked = false,
	}
	setmetatable(packet, packetmeta)
	return packet
end

local function dispatch(direction, raw, packetid, event)
	local list = receivehooks
	if direction == "send" then
		list = sendhooks
	end
	local packet = makepacket(raw, packetid, event)
	local snapshot = table.create(#list)
	for index = 1, #list do
		snapshot[index] = list[index]
	end
	for index = 1, #snapshot do
		local entry = snapshot[index]
		if entry.active then
			pcall(entry.hook, packet)
		end
	end
	return packet.Blocked == true, packet
end

local function addhook(list, hook, name)
	if type(hook) ~= "function" then
		error("raknet." .. name .. ": expected function", 2)
	end
	list[#list + 1] = { hook = hook, active = true }
	everused = true
	lastpoll = -10
	return hook
end

local function removehook(list, hook)
	for index = #list, 1, -1 do
		if list[index].hook == hook then
			list[index].active = false
			table.remove(list, index)
		end
	end
end

local function decodebase64(text)
	if type(text) ~= "string" then
		return ""
	end
	local ok, value = pcall(bi.base64decode, text)
	if ok and type(value) == "string" then
		return value
	end
	return ""
end

function bi.rakpump(generation)
	if pollbusy or not everused then
		return
	end
	local active = #sendhooks > 0 or #receivehooks > 0
	local now = os.clock()
	if not active and now - lastpoll < 0.5 then
		return
	end
	pollbusy = true
	lastpoll = now
	pcall(function()
		local body = bi.bridge("rakpoll", { generation = tonumber(generation) or 0 }, 1)
		if type(body) ~= "string" or body == "" then
			return
		end
		local decoded = bi.jsonDecode(body)
		if type(decoded) ~= "table" then
			return
		end
		if decoded.connected == false then
			connected = false
		else
			connected = true
		end
		local events = decoded.events
		if type(events) ~= "table" then
			return
		end
		local decisions = {}
		for index = 1, #events do
			local event = events[index]
			if type(event) == "table" then
				local direction = "receive"
				if event.direction == "send" then
					direction = "send"
				end
				local blocked = false
				if event.skip ~= true then
					local raw = decodebase64(event.data)
					blocked = dispatch(direction, raw, event.id, event)
				end
				if event.token ~= nil then
					decisions[#decisions + 1] = { token = event.token, blocked = blocked }
				end
			end
		end
		if #decisions > 0 then
			bi.bridge("rakdecide", { decisions = decisions }, 1)
		end
	end)
	pollbusy = false
end

raknetlib.addsendhook = function(hook)
	return addhook(sendhooks, hook, "addsendhook")
end

raknetlib.add_send_hook = raknetlib.addsendhook

raknetlib.removesendhook = function(hook)
	removehook(sendhooks, hook)
end

raknetlib.remove_send_hook = raknetlib.removesendhook

raknetlib.addreceivehook = function(hook)
	return addhook(receivehooks, hook, "addreceivehook")
end

raknetlib.add_receive_hook = raknetlib.addreceivehook

raknetlib.removereceivehook = function(hook)
	removehook(receivehooks, hook)
end

raknetlib.remove_receive_hook = raknetlib.removereceivehook

raknetlib.receive = function(data)
	local raw = readraw(data, "receive")
	local id = #raw > 0 and string.byte(raw, 1) or 0
	local blocked = dispatch("receive", raw, id, nil)
	if not blocked then
		pcall(bi.bridge, "rakreceive", { data = bi.base64encode(raw), id = id }, 1)
	end
end

raknetlib.send = function(data)
	local raw = readraw(data, "send")
	local id = #raw > 0 and string.byte(raw, 1) or 0
	pcall(bi.bridge, "raksend", { data = bi.base64encode(raw), id = id }, 2)
end

raknetlib.stats = function()
	return { Connected = connected }
end

bi.addfunc("raknet", raknetlib)
