do
	bi.addfunc("getconnections", function(signal)
		local state = bi.signalstate(signal)
		local result = {}
		if state ~= nil then
			local connections = state.connections
			for index = 1, #connections do
				result[index] = connections[index]
			end
		end
		return result
	end, "get_connections")

	bi.addfunc("firesignal", function(signal, ...)
		local state = bi.signalstate(signal)
		if state ~= nil then
			bi.signalsend(state, ...)
		end
	end, "fire_signal")
end
