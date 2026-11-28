-------------------------------------------------------------------------------
-- WWII Scenario - in-game setup and historical events
-- Builds the starting world on turn 0 (cities, borders, railways, armies,
-- techs, wars) from WWII_Data.lua, then runs per-turn events:
--   * 1933: Soviet Union forced into war between 1945 and 1950
--           (leaders stay as at the start: MacDonald, Saito, Daladier)
--   * 1942: belligerents locked at war until December 1944
-------------------------------------------------------------------------------
include("WWII_Data")

local SaveDB = Modding.OpenSaveData()
local function GetSave(k) return SaveDB.GetValue(k) end
local function SetSave(k, v) SaveDB.SetValue(k, v) end

local B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
local B64V = {}
for i = 1, #B64 do B64V[B64:sub(i, i)] = i - 1 end

local MONTHS = {"January", "February", "March", "April", "May", "June", "July", "August", "September",
                "October", "November", "December"}

-------------------------------------------------------------------------------
-- mode & calendar
-------------------------------------------------------------------------------
function WWII_GetMode()
	local m = GetSave("WWII_Mode")
	if m then return m end
	-- 1942 (Axis and Allies already at war) is the default; 1933 only when the load screen explicitly chose it
	local v = 0
	if Game.GetCustomOption then v = Game.GetCustomOption("GAMEOPTION_WWII_1933") or 0 end
	if v ~= 1 and PreGame.GetGameOption then v = PreGame.GetGameOption("GAMEOPTION_WWII_1933") or 0 end
	if v == 1 then return "1933" end
	return "1942"
end

function WWII_DateString(turn)
	local mode = WWII_GetMode()
	local start = (mode == "1942") and (1942 * 12 + 11) or (1933 * 12 + 0)
	local m = start + 3 * (turn or Game.GetGameTurn())
	return MONTHS[(m % 12) + 1] .. " " .. math.floor(m / 12)
end

-- turn on which a given month/year is reached in the current mode
local function TurnOf(year, month)
	local mode = WWII_GetMode()
	local start = (mode == "1942") and (1942 * 12 + 11) or (1933 * 12 + 0)
	return math.ceil(((year * 12 + month - 1) - start) / 3)
end

-------------------------------------------------------------------------------
-- players
-------------------------------------------------------------------------------
local CodeToPlayer = {}

local function MapPlayers()
	CodeToPlayer = {}
	local civToCode, minorToCode = {}, {}
	for code, info in pairs(WWII.Majors) do civToCode[info.civ] = code end
	for code, info in pairs(WWII.Minors) do minorToCode[info.type] = code end
	for i = 0, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsEverAlive() then
			if p:IsMinorCiv() then
				local row = GameInfo.MinorCivilizations[p:GetMinorCivType()]
				if row and minorToCode[row.Type] then CodeToPlayer[minorToCode[row.Type]] = i end
			else
				local row = GameInfo.Civilizations[p:GetCivilizationType()]
				if row and civToCode[row.Type] then CodeToPlayer[civToCode[row.Type]] = i end
			end
		end
	end
end

local function P(code)
	local id = CodeToPlayer[code]
	if id == nil then return nil end
	return Players[id]
end

local function TeamOf(code)
	local p = P(code)
	return p and p:GetTeam() or nil
end

-- a nation that still has cities (an absorbed nation is empty and about to be removed)
local function Active(code)
	local p = P(code)
	return p ~= nil and p:IsAlive() and p:GetNumCities() > 0
end

local function OptionOn(name)
	local v = 0
	if Game.GetCustomOption then v = Game.GetCustomOption(name) or 0 end
	if v ~= 1 and PreGame.GetGameOption then v = PreGame.GetGameOption(name) or 0 end
	return v == 1
end

-- alliance command: code of an absorbed nation -> code of the nation that took it over
local Absorbed = {}

-------------------------------------------------------------------------------
-- helpers
-------------------------------------------------------------------------------
local function Decode2(s, idx)  -- idx 0-based plot index
	local a = s:sub(idx * 2 + 1, idx * 2 + 1)
	local b = s:sub(idx * 2 + 2, idx * 2 + 2)
	return (B64V[a] or 0) * 64 + (B64V[b] or 0)
end

local function ID(tbl, key)
	local row = GameInfo[tbl][key]
	return row and row.ID or nil
end

local function UniqueUnit(player, unitType)
	local row = GameInfo.Units[unitType]
	if not row then return nil end
	if not player:IsMinorCiv() then
		local civ = GameInfo.Civilizations[player:GetCivilizationType()].Type
		for o in GameInfo.Civilization_UnitClassOverrides{CivilizationType = civ, UnitClassType = row.Class} do
			if o.UnitType and GameInfo.Units[o.UnitType] then return GameInfo.Units[o.UnitType].ID end
		end
	end
	return row.ID
end

local function Log(s) print("[WWII] " .. tostring(s)) end

-------------------------------------------------------------------------------
-- buildings given to the historical cities
-------------------------------------------------------------------------------
local FORTRESSES = { Leningrad = true, Moscow = true, Stalingrad = true, Sevastopol = true, Valletta = true,
	Gibraltar = true, Tobruk = true, Singapore = true, Paris = true, Berlin = true, London = true, Verdun = true,
	Metz = true, Odessa = true, ["Hong Kong"] = true, Manila = true, Honolulu = true, Truk = true, Rabaul = true }

local function GiveBuildings(city, owner, size, isCapital, isMajor, mode)
	local list = {}
	local function add(b) list[#list + 1] = b end
	local coastal = city:IsCoastal(10)
	local industrial = isMajor and owner ~= "CHN"
	if size >= 2 then add("BUILDING_MONUMENT") end
	if size >= 3 then add("BUILDING_GRANARY") end
	if size >= 4 then add("BUILDING_LIBRARY"); add("BUILDING_MARKET"); add("BUILDING_COLOSSEUM") end
	if size >= 5 then add("BUILDING_WORKSHOP"); add("BUILDING_TEMPLE") end
	if size >= 6 then add("BUILDING_AQUEDUCT") end
	if size >= 7 then add("BUILDING_BANK"); add("BUILDING_THEATRE") end
	if size >= 8 then add("BUILDING_UNIVERSITY") end
	if (industrial and size >= 6) or size >= 10 then add("BUILDING_FACTORY") end
	if industrial and size >= 9 then add("BUILDING_PUBLIC_SCHOOL"); add("BUILDING_HOSPITAL") end
	if industrial and size >= 12 then add("BUILDING_STOCK_EXCHANGE"); add("BUILDING_STADIUM") end
	if coastal and size >= 3 then add("BUILDING_HARBOR") end
	if coastal and industrial and size >= 8 then add("BUILDING_SEAPORT") end
	if isMajor and (isCapital or size >= 9) then add("BUILDING_BARRACKS"); add("BUILDING_ARMORY") end
	if isMajor and isCapital then add("BUILDING_MILITARY_ACADEMY") end
	if mode == "1942" and isMajor and (isCapital or size >= 11) then add("BUILDING_MILITARY_BASE") end
	if size >= 5 or FORTRESSES[city:GetName()] then add("BUILDING_WALLS") end
	if FORTRESSES[city:GetName()] or (isCapital and isMajor) then add("BUILDING_CASTLE"); add("BUILDING_ARSENAL") end
	for _, b in ipairs(list) do
		local id = ID("Buildings", b)
		if id then city:SetNumRealBuilding(id, 1) end
	end
end

-------------------------------------------------------------------------------
-- improvements around cities
-------------------------------------------------------------------------------
local ImpForResource = {}
local function BuildImprovementTable()
	for row in GameInfo.Improvement_ResourceTypes() do
		local imp = GameInfo.Improvements[row.ImprovementType]
		local res = GameInfo.Resources[row.ResourceType]
		if imp and res and not imp.SpecificCivRequired and imp.Type ~= "IMPROVEMENT_LANDMARK" then
			ImpForResource[res.ID] = ImpForResource[res.ID] or {}
			table.insert(ImpForResource[res.ID], imp.ID)
		end
	end
end

local function Improve(city, density)
	local owner = city:GetOwner()
	local team = Players[owner]:GetTeam()
	local farm, mine = ID("Improvements", "IMPROVEMENT_FARM"), ID("Improvements", "IMPROVEMENT_MINE")
	local hills = PlotTypes.PLOT_HILLS
	for i = 0, city:GetNumCityPlots() - 1 do
		local plot = city:GetCityIndexPlot(i)
		if plot and plot:GetOwner() == owner and not plot:IsCity() and plot:GetImprovementType() == -1 then
			local res = plot:GetResourceType(-1)
			local done = false
			if res ~= -1 and ImpForResource[res] then
				for _, imp in ipairs(ImpForResource[res]) do
					if plot:CanHaveImprovement(imp, team) then plot:SetImprovementType(imp); done = true; break end
				end
			end
			if not done and not plot:IsWater() and math.random() < density then
				if plot:GetPlotType() == hills and mine and plot:CanHaveImprovement(mine, team) then
					plot:SetImprovementType(mine)
				elseif plot:GetFeatureType() == -1 and farm and plot:CanHaveImprovement(farm, team) then
					plot:SetImprovementType(farm)
				end
			end
		end
	end
end

-------------------------------------------------------------------------------
-- the setup
-------------------------------------------------------------------------------
local function CollectAllUnits()
	local list = {}
	for i = 0, GameDefines.MAX_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsEverAlive() then
			for u in p:Units() do list[#list + 1] = { i, u:GetID() } end
		end
	end
	return list
end

local function KillUnitList(list)
	for _, e in ipairs(list) do
		local u = Players[e[1]]:GetUnitByID(e[2])
		if u then u:Kill(false, -1) end
	end
end

local function ClearPlot(plot)
	local list = {}
	for i = 0, plot:GetNumUnits() - 1 do
		local u = plot:GetUnit(i)
		if u then list[#list + 1] = u end
	end
	for _, u in ipairs(list) do u:Kill(false, -1) end
end

local function GrantTechs(mode)
	local techs = WWII["Techs" .. mode]
	local function give(player, list)
		if not player or not list then return end
		local team = Teams[player:GetTeam()]
		for _, t in ipairs(list) do
			local id = ID("Technologies", t)
			-- extra args (player, first, announce) suppress the notification where the engine reads them
			if id and not team:IsHasTech(id) then team:SetHasTech(id, true, -1, false, false) end
		end
	end
	for _, code in ipairs(WWII.MajorOrder) do give(P(code), techs[code]) end
	for code, info in pairs(WWII.Minors) do
		give(P(code), info.european and techs.MINOR_EU or techs.MINOR_OTHER)
	end
end

local function FoundCities(mode)
	local cityByIndex = {}
	local cities = WWII["Cities" .. mode]
	for idx, c in ipairs(cities) do
		local name, x, y, owner, size, isCapital = c[1], c[2], c[3], c[4], c[5], c[6]
		local player = P(owner)
		local plot = Map.GetPlot(x, y)
		if player and plot and not plot:IsCity() then
			ClearPlot(plot)
			if plot:GetFeatureType() ~= -1 and plot:GetFeatureType() ~= GameInfo.Features.FEATURE_FLOOD_PLAINS.ID then
				plot:SetFeatureType(-1)
			end
			local city = player:InitCity(x, y)
			if city then
				city:SetName(name)
				city:SetPopulation(size, true)
				local palace = ID("Buildings", "BUILDING_PALACE")
				if palace then city:SetNumRealBuilding(palace, isCapital and 1 or 0) end
				GiveBuildings(city, owner, size, isCapital, WWII.Majors[owner] ~= nil, mode)
				cityByIndex[idx] = city
			end
		elseif not player then
			Log("no player for " .. owner .. " (city " .. name .. ")")
		end
	end
	return cityByIndex
end

local function ClaimTerritory(mode, cityByIndex)
	local s = WWII["Territory" .. mode]
	local n = WWII_W * WWII_H
	for i = 0, n - 1 do
		local idx = Decode2(s, i)
		if idx > 0 then
			local city = cityByIndex[idx]
			if city then
				local plot = Map.GetPlotByIndex(i)
				if plot and not plot:IsCity() then plot:SetOwner(city:GetOwner(), city:GetID(), true, true) end
			end
		end
	end
end

local function BuildRoutes(mode)
	local s = WWII["Routes" .. mode]
	local road, rail = ID("Routes", "ROUTE_ROAD"), ID("Routes", "ROUTE_RAILROAD")
	for i = 0, WWII_W * WWII_H - 1 do
		local c = s:sub(i + 1, i + 1)
		if c == "1" or c == "2" then
			local plot = Map.GetPlotByIndex(i)
			if plot and not plot:IsWater() then plot:SetRouteType(c == "2" and rail or road) end
		end
	end
end

local function SpawnUnits(mode)
	local n = 0
	for _, u in ipairs(WWII["Units" .. mode]) do
		local player = P(u[1])
		if player then
			local id = UniqueUnit(player, u[2])
			if id then
				local unit = player:InitUnit(id, u[3], u[4])
				if unit then
					n = n + 1
					if mode == "1942" and unit:IsCombatUnit() then unit:SetExperience(10) end
				end
			end
		end
	end
	-- every major also gets workers to keep its economy running
	local worker = ID("Units", "UNIT_WORKER")
	for _, code in ipairs(WWII.MajorOrder) do
		local p = P(code)
		if p and worker then
			local k = 0
			for city in p:Cities() do
				if k >= 4 then break end
				if city:GetPopulation() >= 6 then p:InitUnit(worker, city:GetX(), city:GetY()); k = k + 1 end
			end
		end
	end
	Log("spawned " .. n .. " units")
end

local STRATEGIC = {"RESOURCE_OIL", "RESOURCE_COAL", "RESOURCE_IRON", "RESOURCE_HORSE", "RESOURCE_ALUMINUM", "RESOURCE_URANIUM"}
local function CoverResourceDeficits()
	-- the starting armies represent stockpiles, synthetic fuel and Lend-Lease: no great power starts in shortage
	for i = 0, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsAlive() then
			for _, r in ipairs(STRATEGIC) do
				local id = ID("Resources", r)
				if id then
					local avail = p:GetNumResourceAvailable(id, true)
					if avail < 0 and p.ChangeNumResourceTotal then p:ChangeNumResourceTotal(id, -avail + 2) end
				end
			end
		end
	end
end

local function MeetEveryone()
	for i = 0, GameDefines.MAX_CIV_TEAMS - 1 do
		local ti = Teams[i]
		if ti and ti:IsAlive() then
			for j = 0, GameDefines.MAX_CIV_TEAMS - 1 do
				if i ~= j and Teams[j] and Teams[j]:IsAlive() and not ti:IsHasMet(j) then ti:Meet(j) end
			end
		end
	end
end

local function IsPeacePair(a, b)
	for _, pr in ipairs(WWII.Peace1942) do
		if (pr[1] == a and pr[2] == b) or (pr[1] == b and pr[2] == a) then return true end
	end
	return false
end

local function DeclareWars1942()
	for _, a in ipairs(WWII.Axis) do
		for _, b in ipairs(WWII.Allies) do
			local ta, tb = TeamOf(a), TeamOf(b)
			if Active(a) and Active(b) and ta ~= tb and not IsPeacePair(a, b) and not Teams[ta]:IsAtWar(tb) then
				Teams[ta]:DeclareWar(tb)
				if Teams[ta].SetPermanentWarPeace then
					Teams[ta]:SetPermanentWarPeace(tb, true)
					Teams[tb]:SetPermanentWarPeace(ta, true)
				end
			end
		end
	end
end

local function MinorRelations(mode)
	for code, rel in pairs(WWII["MinorRelations" .. mode] or {}) do
		local minor = P(code)
		if minor and minor:IsAlive() then
			local ally = P(Absorbed[rel.ally] or rel.ally)
			if ally then minor:ChangeMinorCivFriendshipWithMajor(ally:GetID(), 120) end
			for _, w in ipairs(rel.wars) do
				local tw = TeamOf(w)
				if tw and not Teams[minor:GetTeam()]:IsAtWar(tw) then Teams[minor:GetTeam()]:DeclareWar(tw) end
			end
		end
	end
end

local function RenameMinors1942()
	for code, info in pairs(WWII.Minors) do
		local p = P(code)
		if p and info.name1942 then
			pcall(function()
				PreGame.SetCivilizationDescription(p:GetID(), info.name1942)
				PreGame.SetCivilizationShortDescription(p:GetID(), info.name1942)
			end)
		end
	end
end

local function StartingGold(mode)
	local gold1933 = { GER = 400, SOV = 700, USA = 1500, GBR = 1500, ITA = 400, CHN = 300, JPN = 600, FRA = 900 }
	local gold1942 = { GER = 1000, SOV = 800, USA = 3000, GBR = 1500, ITA = 400, CHN = 400, JPN = 1000, FRA = 500 }
	local g = (mode == "1942") and gold1942 or gold1933
	for code, amount in pairs(g) do
		local p = P(code)
		if p and not Absorbed[code] then p:SetGold(amount) end
	end
	for code, into in pairs(Absorbed) do   -- an absorbed nation's treasury goes to its new commander
		local p = P(into)
		if p and g[code] then p:ChangeGold(g[code]) end
	end
end

local function KillEmptyPlayers()
	-- minors that do not exist in this year (e.g. Poland in 1942) have no cities: remove them cleanly
	for i = 0, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsAlive() and p:GetNumCities() == 0 then
			local list = {}
			for u in p:Units() do list[#list + 1] = u end
			for _, u in ipairs(list) do u:Kill(false, -1) end
			if p.KillCities then pcall(function() p:KillCities() end) end
		end
	end
end

local function RevealMap()
	-- the whole world is already explored in both start dates
	local teams = {}
	for i = 0, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsAlive() and not p:IsMinorCiv() then teams[#teams + 1] = p:GetTeam() end
	end
	for i = 0, Map.GetNumPlots() - 1 do
		local plot = Map.GetPlotByIndex(i)
		if plot then
			for _, t in ipairs(teams) do plot:SetRevealed(t, true) end
		end
	end
	if Game.UpdateFOW then pcall(function() Game.UpdateFOW(true) end) end
	if UI.RequestMinimapBroadcast then pcall(UI.RequestMinimapBroadcast) end
end

local function LockBlocs1942(locked)
	-- not a free-for-all: Axis members cannot attack each other, nor Allies each other, until December 1944
	for _, bloc in ipairs({WWII.Axis, WWII.Allies}) do
		for _, a in ipairs(bloc) do
			for _, b in ipairs(bloc) do
				local ta, tb = TeamOf(a), TeamOf(b)
				if Active(a) and Active(b) and ta ~= tb and Teams[ta].SetPermanentWarPeace and not Teams[ta]:IsAtWar(tb) then
					Teams[ta]:SetPermanentWarPeace(tb, locked)
				end
			end
		end
	end
end

local PROD = {
	infantry = {"UNIT_INFANTRY", "UNIT_GREAT_WAR_INFANTRY", "UNIT_RIFLEMAN"},
	tank     = {"UNIT_TANK", "UNIT_WWI_TANK"},
	aircraft = {"UNIT_FIGHTER", "UNIT_BOMBER", "UNIT_TRIPLANE", "UNIT_WWI_BOMBER"},
}
local function StartProduction()
	-- every city of every great power starts the game building infantry, a tank or an aircraft
	-- (cities of size 5+ rotate infantry -> tank -> aircraft; smaller ones raise infantry)
	local cycle = {"infantry", "tank", "aircraft"}
	for _, code in ipairs(WWII.MajorOrder) do
		local p = P(code)
		if p and p:IsAlive() then
			local k = 0
			for city in p:Cities() do
				local want = "infantry"
				if city:GetPopulation() >= 5 then want = cycle[k % 3 + 1]; k = k + 1 end
				local chosen = nil
				for _, kind in ipairs({want, "infantry", "tank", "aircraft"}) do
					for _, ut in ipairs(PROD[kind]) do
						local id = UniqueUnit(p, ut)
						if id and city:CanTrain(id, false, false, false, false) then chosen = id; break end
					end
					if chosen then break end
				end
				if chosen then
					city:ClearOrderQueue()
					city:PushOrder(OrderTypes.ORDER_TRAIN, chosen, -1, false, false, false)
				end
			end
		end
	end
end

local MODE_LEADERS = {
	["1933"] = { GBR = "LEADER_WW2_MACDONALD", JPN = "LEADER_WW2_SAITO", FRA = "LEADER_WW2_DALADIER" },
	["1942"] = { GBR = "LEADER_WW2_CHURCHILL", JPN = "LEADER_WW2_TOJO", FRA = "LEADER_WW2_DEGAULLE" },
}
local function ApplyModeLeaders(mode)
	-- the single-player setup screen already picks these; in multiplayer the lobby cannot, so fix them here
	for code, lt in pairs(MODE_LEADERS[mode]) do
		local p, row = P(code), GameInfo.Leaders[lt]
		if p and row and p:GetLeaderType() ~= row.ID then
			PreGame.SetLeaderType(p:GetID(), row.ID)
			pcall(function() PreGame.SetLeaderName(p:GetID(), Locale.ConvertTextKey(row.Description)) end)
		end
	end
end

local function GiveWarEconomy(iPlayer)
	-- hidden +400% production building in every city (re-added after a city is founded or captured)
	local row = GameInfo.Buildings.BUILDING_WWII_WAR_ECONOMY
	if not row then return end
	local function give(p)
		if p and p:IsAlive() then
			for city in p:Cities() do
				if city:GetNumRealBuilding(row.ID) == 0 then city:SetNumRealBuilding(row.ID, 1) end
			end
		end
	end
	if iPlayer then give(Players[iPlayer]) return end
	for i = 0, GameDefines.MAX_CIV_PLAYERS - 1 do give(Players[i]) end
end

local function AbsorbNation(src, dst)
	-- hand every city and unit of src to dst (alliance command)
	local units = {}
	for u in src:Units() do
		units[#units + 1] = { id = u:GetID(), type = u:GetUnitType(), x = u:GetX(), y = u:GetY(),
		                      xp = u:GetExperience(), dmg = u:GetDamage() }
	end
	for _, e in ipairs(units) do
		local u = src:GetUnitByID(e.id)
		if u then u:Kill(false, -1) end
	end
	local cities = {}
	for city in src:Cities() do
		cities[#cities + 1] = { city = city, x = city:GetX(), y = city:GetY(), pop = city:GetPopulation(), name = city:GetName() }
	end
	local palace = ID("Buildings", "BUILDING_PALACE")
	for _, c in ipairs(cities) do
		dst:AcquireCity(c.city, false, true)   -- a gift, not a conquest: no resistance, no population loss
		local nc = Map.GetPlot(c.x, c.y):GetPlotCity()
		if nc then
			nc:SetName(c.name)
			if nc:GetPopulation() ~= c.pop then nc:SetPopulation(c.pop, true) end
			if palace and nc:GetNumRealBuilding(palace) > 0 and not nc:IsCapital() then nc:SetNumRealBuilding(palace, 0) end
		end
	end
	for _, e in ipairs(units) do
		local u = dst:InitUnit(e.type, e.x, e.y)
		if u then
			if e.xp and e.xp > 0 then u:SetExperience(e.xp) end
			if e.dmg and e.dmg > 0 then u:SetDamage(e.dmg) end
		end
	end
	Log("absorbed " .. #cities .. " cities and " .. #units .. " units")
end

local function AllianceCommand()
	-- each bloc goes to its first human player; the other computer-run great powers of that bloc are absorbed.
	-- Human-run nations are never absorbed (multiplayer: a second human on the same side keeps their nation).
	Absorbed = {}
	for _, bloc in ipairs({WWII.Axis, WWII.Allies}) do
		local commander = nil
		for _, code in ipairs(bloc) do
			local p = P(code)
			if p and p:IsAlive() and p:IsHuman() and (commander == nil or p:GetID() < P(commander):GetID()) then commander = code end
		end
		if commander then
			for _, code in ipairs(bloc) do
				local p = P(code)
				if code ~= commander and p and p:IsAlive() and not p:IsHuman() then
					Log("alliance command: " .. code .. " -> " .. commander)
					AbsorbNation(p, P(commander))
					Absorbed[code] = commander
				end
			end
		end
	end
end

local function AllyFriendship1942()
	-- members of the same bloc start with a declaration of friendship (where the engine allows forcing one)
	for _, bloc in ipairs({WWII.Axis, WWII.Allies}) do
		for _, a in ipairs(bloc) do
			for _, b in ipairs(bloc) do
				local pa, pb = P(a), P(b)
				if a < b and Active(a) and Active(b) and pa.DoForceDoF and not (pa.IsDoF and pa:IsDoF(pb:GetID())) then
					local ok, err = pcall(function() pa:DoForceDoF(pb:GetID()) end)
					if not ok then Log("friendship " .. a .. "-" .. b .. " failed: " .. tostring(err)) end
				end
			end
		end
	end
end

local function SetupDone()
	-- save data, plus a fallback that does not depend on it (multiplayer): a fresh game has no cities yet
	if GetSave("WWII_SetupDone") == 1 then return true end
	for i = 0, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsAlive() and p:GetNumCities() > 0 then return true end
	end
	return false
end

local function Step(name, fn, ...)
	-- each setup step runs on its own: one failure must not skip the rest (e.g. the declarations of war)
	local ok, err = pcall(fn, ...)
	if not ok then Log("setup step " .. name .. " failed: " .. tostring(err)) end
	return ok
end

function WWII_Setup()
	if SetupDone() then return end
	local mode = WWII_GetMode()
	Log("setting up " .. mode)
	math.randomseed(1939)
	MapPlayers()
	Step("improvement table", BuildImprovementTable)
	local startingUnits = CollectAllUnits()   -- settlers & scouts placed by the game; removed once the cities exist
	Step("techs", GrantTechs, mode)
	local cityByIndex = {}
	Step("cities", function() cityByIndex = FoundCities(mode) end)
	Step("remove starting units", KillUnitList, startingUnits)
	Step("territory", ClaimTerritory, mode, cityByIndex)
	Step("routes", BuildRoutes, mode)
	Step("improvements", function()
		for _, city in pairs(cityByIndex) do
			local isMajor = not Players[city:GetOwner()]:IsMinorCiv()
			Improve(city, isMajor and 0.6 or 0.3)
		end
	end)
	Step("units", SpawnUnits, mode)
	if OptionOn("GAMEOPTION_WWII_ALLIANCE") then Step("alliance command", AllianceCommand) end
	Step("resources", CoverResourceDeficits)
	Step("war economy", GiveWarEconomy)
	Step("production", StartProduction)
	Step("leaders", ApplyModeLeaders, mode)
	Step("meet", MeetEveryone)
	Step("reveal map", RevealMap)
	if mode == "1942" then
		Step("wars", DeclareWars1942)
		Step("bloc peace", LockBlocs1942, true)
		Step("allied friendship", AllyFriendship1942)
		Step("rename minors", RenameMinors1942)
		if Game.SetStartYear then pcall(function() Game.SetStartYear(1942) end) end
	end
	Step("minor relations", MinorRelations, mode)
	Step("gold", StartingGold, mode)
	Step("remove empty players", KillEmptyPlayers)
	SetSave("WWII_Mode", mode)
	if mode == "1933" then
		-- the Soviet Union must be at war by a secret year between 1945 and 1950
		SetSave("WWII_SovietDeadline", TurnOf(1945, 1) + math.random(0, 20))
	end
	SetSave("WWII_SetupDone", 1)
	-- centre the camera on the human player's capital
	local active = Players[Game.GetActivePlayer()]
	if active and active:GetCapitalCity() then
		UI.LookAt(active:GetCapitalCity():Plot(), 0)
	end
	local text
	if mode == "1942" then
		text = "December 1942. The Axis powers - Germany, Italy and Japan - are at war with the Soviet Union, the British Empire, the United States, China and Free France. (Japan and the Soviet Union are bound by their 1941 neutrality pact.) Wars cannot be ended by treaty before December 1944.\n\nOne year = 4 turns."
	else
		text = "January 1933. Adolf Hitler has just become Chancellor of Germany. The world is at peace - for now.\n\nForm alliances, rearm and try to head off war. Somewhere between 1945 and 1950 the Soviet Union will go to war.\n\nOne year = 4 turns."
	end
	ShowPopup("World War II - " .. WWII_DateString(0), text)
end

-------------------------------------------------------------------------------
-- events
-------------------------------------------------------------------------------
local function Notify(text, summary, x, y)
	local active = Players[Game.GetActivePlayer()]
	if active then active:AddNotification(NotificationTypes.NOTIFICATION_GENERIC, text, summary, x or -1, y or -1) end
end

local function SovietDeadline()
	local sov = P("SOV")
	if not sov or not sov:IsAlive() then return end
	local team = Teams[sov:GetTeam()]
	for _, code in ipairs(WWII.MajorOrder) do
		local t = TeamOf(code)
		if t and t ~= sov:GetTeam() and team:IsAtWar(t) then return end   -- already at war
	end
	local target = nil
	for _, code in ipairs({"GER", "JPN", "ITA", "GBR", "FRA", "USA", "CHN"}) do
		local p = P(code)
		if p and p:IsAlive() and p:GetTeam() ~= sov:GetTeam() then target = code; break end
	end
	if target then
		team:DeclareWar(TeamOf(target))
		local name = Locale.ConvertTextKey(GameInfo.Civilizations[P(target):GetCivilizationType()].ShortDescription)
		ShowPopup("The Soviet Union goes to war", "Stalin has decided that the time has come. The Soviet Union declares war on " .. name .. ".")
		Notify("The Soviet Union has declared war on " .. name .. "!", "Soviet declaration of war")
	end
end

local g_LastTurn = -1
local function OnTurn()
	if not SetupDone() then return end
	if Game.GetGameTurn() == g_LastTurn then return end   -- PlayerDoTurn fires once per player: act once per turn
	g_LastTurn = Game.GetGameTurn()
	MapPlayers()
	local mode = WWII_GetMode()
	local turn = Game.GetGameTurn()
	if mode == "1933" then
		local deadline = GetSave("WWII_SovietDeadline") or TurnOf(1947, 1)   -- fallback if save data is unavailable
		if deadline and GetSave("WWII_SovietWar") ~= 1 and turn >= deadline then
			SetSave("WWII_SovietWar", 1)
			SovietDeadline()
		end
	else
		if turn <= 2 then
			-- safety net: any Axis/Allied pair not yet at war declares on the first turns
			local missing = 0
			for _, a in ipairs(WWII.Axis) do for _, b in ipairs(WWII.Allies) do
				local ta, tb = TeamOf(a), TeamOf(b)
				if Active(a) and Active(b) and ta ~= tb and not IsPeacePair(a, b) and not Teams[ta]:IsAtWar(tb) then missing = missing + 1 end
			end end
			if missing > 0 then
				Step("meet", MeetEveryone)
				Step("wars", DeclareWars1942)
				Step("bloc peace", LockBlocs1942, true)
				Log("turn " .. turn .. ": declared " .. missing .. " missing Axis/Allied wars")
				Notify("The Axis and the Allies are at war.", "World War")
			end
		end
		if GetSave("WWII_PeaceAllowed") ~= 1 and turn >= TurnOf(1944, 12) then
			SetSave("WWII_PeaceAllowed", 1)
			for _, a in ipairs(WWII.Axis) do
				for _, b in ipairs(WWII.Allies) do
					local ta, tb = TeamOf(a), TeamOf(b)
					if ta and tb and Teams[ta].SetPermanentWarPeace then
						Teams[ta]:SetPermanentWarPeace(tb, false)
						Teams[tb]:SetPermanentWarPeace(ta, false)
					end
				end
			end
			Step("bloc peace", LockBlocs1942, false)
			Notify("Belligerents may now negotiate peace.", "Peace negotiations possible")
		end
	end
end

-------------------------------------------------------------------------------
-- popup
-------------------------------------------------------------------------------
function ShowPopup(title, text)
	Controls.PopupTitle:SetText(title)
	Controls.PopupText:SetText(text)
	Controls.PopupBox:SetHide(false)
	ContextPtr:SetHide(false)
end
Controls.PopupOK:RegisterCallback(Mouse.eLClick, function() Controls.PopupBox:SetHide(true) end)

ContextPtr:SetInputHandler(function(uiMsg, wParam, lParam)
	if not Controls.PopupBox:IsHidden() and uiMsg == KeyEvents.KeyDown and (wParam == Keys.VK_RETURN or wParam == Keys.VK_ESCAPE) then
		Controls.PopupBox:SetHide(true)
		return true
	end
	return false
end)

-------------------------------------------------------------------------------
-- hooks
-------------------------------------------------------------------------------
-- GameEvents run inside the simulation on every machine in step (multiplayer-safe); UI events do not
GameEvents.PlayerDoTurn.Add(function(iPlayer)
	local ok, err = pcall(OnTurn)
	if not ok then Log("turn error: " .. tostring(err)) end
	if SetupDone() then pcall(GiveWarEconomy, iPlayer) end
end)
Events.LoadScreenClose.Add(function()
	local ok, err = pcall(WWII_Setup)
	if not ok then Log("setup error: " .. tostring(err)) end
end)
