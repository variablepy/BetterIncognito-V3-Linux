do
	local typefn = type
	local pcallfn = pcall
	local getenvfn = bi.getfunc("getsenv")
	local requirefn = bi.getfunc("require")
	local setfenvfn = bi.getfunc("setfenv")

	local function scriptclosure(script)
		local env = nil
		if typefn(getenvfn) == "function" then
			local ok, value = pcallfn(getenvfn, script)
			if ok and typefn(value) == "table" then
				env = value
			end
		end
		if env == nil then
			env = setmetatable({ script = script }, {
				__index = function(_, key)
					return bi.gameenv[key]
				end,
			})
		end
		local ismodule = false
		pcallfn(function()
			ismodule = script.ClassName == "ModuleScript"
		end)
		local wrapper = function()
			if ismodule and typefn(requirefn) == "function" then
				return requirefn(script)
			end
			return nil
		end
		if typefn(setfenvfn) == "function" then
			pcallfn(setfenvfn, wrapper, env)
		end
		return wrapper
	end

	bi.addfunc("getscriptclosure", scriptclosure)
end
