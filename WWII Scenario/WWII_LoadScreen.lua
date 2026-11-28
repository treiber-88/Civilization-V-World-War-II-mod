----------------------------------------------------------------
-- WWII scenario load screen: choose start date, nation and difficulty
-- (structure follows the Civil War scenario load screen)
----------------------------------------------------------------
include( "IconSupport" );
include( "UniqueBonuses" );

ksModID = "d620bccb-50a2-4890-8bf3-c7d60d4585e4";

-- player order: slot of each major nation (human is moved to slot 0)
ktCivs = { "GER", "SOV", "USA", "GBR", "ITA", "CHN", "JPN", "FRA" };
ktCivTypes = {
	GER = "CIVILIZATION_WW2_GERMANY", SOV = "CIVILIZATION_WW2_USSR", USA = "CIVILIZATION_WW2_USA",
	GBR = "CIVILIZATION_WW2_BRITAIN", ITA = "CIVILIZATION_WW2_ITALY", CHN = "CIVILIZATION_WW2_CHINA",
	JPN = "CIVILIZATION_WW2_JAPAN", FRA = "CIVILIZATION_WW2_FRANCE",
};
ktLeaders = {
	["1933"] = { GER = "LEADER_WW2_HITLER", SOV = "LEADER_WW2_STALIN", USA = "LEADER_WW2_ROOSEVELT", GBR = "LEADER_WW2_MACDONALD",
	             ITA = "LEADER_WW2_MUSSOLINI", CHN = "LEADER_WW2_CHIANG", JPN = "LEADER_WW2_SAITO", FRA = "LEADER_WW2_DALADIER" },
	["1942"] = { GER = "LEADER_WW2_HITLER", SOV = "LEADER_WW2_STALIN", USA = "LEADER_WW2_ROOSEVELT", GBR = "LEADER_WW2_CHURCHILL",
	             ITA = "LEADER_WW2_MUSSOLINI", CHN = "LEADER_WW2_CHIANG", JPN = "LEADER_WW2_TOJO", FRA = "LEADER_WW2_DEGAULLE" },
};
ktMaxTurns = { ["1933"] = 92, ["1942"] = 40 };   -- January 1956 / December 1952
kNumMinors = 41;

g_Mode = "1942";
g_CurrentCode = nil;   -- nil = random
g_Alliance = false;    -- true = the player commands every great power of their bloc

----------------------------------------------------------------
function OnBack()
	if(not Controls.SelectCivScrollPanel:IsHidden()) then
		ToggleCivSelection();
	else
		UIManager:DequeuePopup( ContextPtr );
	end
end
Controls.BackButton:RegisterCallback(Mouse.eLClick, OnBack);

ContextPtr:SetInputHandler( function(uiMsg, wParam, lParam)
	if uiMsg == KeyEvents.KeyDown then
		if wParam == Keys.VK_ESCAPE or wParam == Keys.VK_RETURN then
			OnBack();
		end
	end
	return true;
end);

----------------------------------------------------------------
function LeaderFor(code)
	return GameInfo.Leaders[ktLeaders[g_Mode][code]];
end

Controls.StartButton:RegisterCallback(Mouse.eLClick, function()
	PreGame.Reset();

	local iModVersion = Modding.GetActivatedModVersion(ksModID);
	local mapFile = Modding.GetEvaluatedFilePath(ksModID, iModVersion, "WWII_Earth.Civ5Map");

	PreGame.SetLoadWBScenario(false);
	PreGame.SetRandomMapScript(false);
	PreGame.SetMapScript(mapFile.EvaluatedPath);
	PreGame.SetWorldSize(GameInfo.Worlds["WORLDSIZE_HUGE"].ID);
	PreGame.SetGameSpeed(GameInfo.GameSpeeds["GAMESPEED_STANDARD"].ID);
	PreGame.SetEra(GameInfo.Eras["ERA_ANCIENT"].ID);
	PreGame.SetMaxTurns(ktMaxTurns[g_Mode]);

	PreGame.SetGameOption("GAMEOPTION_WWII_1942", (g_Mode == "1942") and 1 or 0);
	PreGame.SetGameOption("GAMEOPTION_WWII_1933", (g_Mode == "1933") and 1 or 0);
	PreGame.SetGameOption("GAMEOPTION_WWII_ALLIANCE", g_Alliance and 1 or 0);
	PreGame.SetGameOption("GAMEOPTION_NO_BARBARIANS", 1);
	PreGame.SetGameOption("GAMEOPTION_NO_GOODY_HUTS", 1);
	PreGame.SetGameOption("GAMEOPTION_NO_CITY_RAZING", 1);

	for row in GameInfo.Victories() do
		PreGame.SetVictory(row.ID, row.Type == "VICTORY_TIME" or row.Type == "VICTORY_DOMINATION");
	end

	local code = g_CurrentCode;
	if code == nil then code = ktCivs[math.random(1, #ktCivs)]; end

	local order = { code };
	for _, c in ipairs(ktCivs) do
		if c ~= code then table.insert(order, c); end
	end

	local aiHandicap = GameInfo.HandicapInfos["HANDICAP_AI_DEFAULT"].ID;
	for slot = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local c = order[slot + 1];
		if c then
			PreGame.SetSlotStatus(slot, (slot == 0) and SlotStatus.SS_TAKEN or SlotStatus.SS_COMPUTER);
			PreGame.SetCivilization(slot, GameInfo.Civilizations[ktCivTypes[c]].ID);
			PreGame.SetLeaderType(slot, LeaderFor(c).ID);
			PreGame.SetTeam(slot, slot);
			PreGame.SetHandicap(slot, (slot == 0) and g_CurrentDifficulty or aiHandicap);
		else
			PreGame.SetSlotStatus(slot, SlotStatus.SS_CLOSED);
		end
	end
	PreGame.SetNumMinorCivs(kNumMinors);

	Events.SerialEventStartGame();
	UIManager:SetUICursor( 1 );
end);

----------------------------------------------------------------
function DifficultySelected(button, difficulty)
	g_CurrentDifficulty = difficulty;
	g_CurrentDifficultyButton.SelectionAnim:SetHide(true);
	button.SelectionAnim:SetHide(false);
	g_CurrentDifficultyButton = button;
end

function SetMode(mode)
	g_Mode = mode;
	local sel = "[COLOR_POSITIVE_TEXT]";
	Controls.Mode1933Label:SetText(((mode == "1933") and sel or "") .. Locale.ConvertTextKey("TXT_KEY_WWII_MODE_1933") .. ((mode == "1933") and "[ENDCOLOR]" or ""));
	Controls.Mode1942Label:SetText(((mode == "1942") and sel or "") .. Locale.ConvertTextKey("TXT_KEY_WWII_MODE_1942") .. ((mode == "1942") and "[ENDCOLOR]" or ""));
	Controls.Mode1933:SetToolTipString(Locale.ConvertTextKey("TXT_KEY_WWII_MODE_1933_HELP"));
	Controls.Mode1942:SetToolTipString(Locale.ConvertTextKey("TXT_KEY_WWII_MODE_1942_HELP"));
	if not Controls.SelectCivScrollPanel:IsHidden() then BuildCivSelectList(); end
	SetPlayer(g_CurrentCode);
end

function SetAlliance(on)
	g_Alliance = on;
	local key = on and "TXT_KEY_WWII_ALLIANCE_ON" or "TXT_KEY_WWII_ALLIANCE_OFF";
	Controls.AllianceLabel:SetText((on and "[COLOR_POSITIVE_TEXT]" or "") .. Locale.ConvertTextKey(key) .. (on and "[ENDCOLOR]" or ""));
	Controls.AllianceButton:SetToolTipString(Locale.ConvertTextKey("TXT_KEY_WWII_OPTION_ALLIANCE_HELP"));
end

function Initialize()
	local defaultDifficulty = GameInfo.HandicapInfos["HANDICAP_PRINCE"] or GameInfo.HandicapInfos()();
	g_CurrentDifficulty = defaultDifficulty.ID;

	for info in GameInfo.HandicapInfos("Type <> 'HANDICAP_AI_DEFAULT'") do
		local controlTable = {};
		ContextPtr:BuildInstanceForControl( "ItemInstance", controlTable, Controls.DifficultyStack );
		if(info.ID == g_CurrentDifficulty) then
			g_CurrentDifficultyButton = controlTable;
			controlTable.SelectionAnim:SetHide(false);
		end
		IconHookup( info.PortraitIndex, 64, info.IconAtlas, controlTable.Icon );
		controlTable.Help:LocalizeAndSetText(info.Help);
		controlTable.Name:LocalizeAndSetText(info.Description);
		controlTable.Button:SetToolTipString(Locale.ConvertTextKey( info.Help ) );
		controlTable.Button:RegisterCallback(Mouse.eLClick, function() DifficultySelected(controlTable, info.ID); end);
	end

	Controls.CivilizationButton:RegisterCallback(Mouse.eLClick, function() ToggleCivSelection() end);
	Controls.Mode1933:RegisterCallback(Mouse.eLClick, function() SetMode("1933") end);
	Controls.Mode1942:RegisterCallback(Mouse.eLClick, function() SetMode("1942") end);
	Controls.AllianceButton:RegisterCallback(Mouse.eLClick, function() SetAlliance(not g_Alliance) end);

	Controls.DifficultyStack:CalculateSize();
	Controls.DifficultyStack:ReprocessAnchoring();
	Controls.DifficultyScrollPanel:CalculateInternalSize();

	BuildCivSelectList();
	SetMode("1942");
	SetAlliance(false);
end

function ToggleCivSelection()
	local hide = not Controls.SelectCivScrollPanel:IsHidden();
	if not hide then BuildCivSelectList(); end
	Controls.SelectCivScrollPanel:SetHide(hide);
	Controls.DifficultySelectionBox:SetHide(not hide);
	Controls.DoMBox:SetHide(not hide);
	Controls.StartButton:SetHide(not hide);
	Controls.ModeStack:SetHide(not hide);
end

local function CivColors(civ)
	local colorSet = GameInfo.PlayerColors[civ.DefaultPlayerColor];
	local p = GameInfo.Colors[colorSet.PrimaryColor];
	local s = GameInfo.Colors[colorSet.SecondaryColor];
	return Vector4(p.Red, p.Green, p.Blue, p.Alpha), Vector4(s.Red, s.Green, s.Blue, s.Alpha);
end

local function TraitOf(leader)
	local lt = GameInfo.Leader_Traits("LeaderType ='" .. leader.Type .. "'")();
	return GameInfo.Traits[lt.TraitType];
end

function BuildCivSelectList()
	Controls.SelectCivStack:DestroyAllChildren();

	if g_CurrentCode ~= nil then
		local controlTable = {};
		ContextPtr:BuildInstanceForControl( "SelectCivInstance", controlTable, Controls.SelectCivStack );
		controlTable.Button:RegisterCallback( Mouse.eLClick, function() SetPlayer(nil); ToggleCivSelection(); end );
		controlTable.Title:LocalizeAndSetText("TXT_KEY_RANDOM_LEADER");
		controlTable.Description:LocalizeAndSetText("TXT_KEY_RANDOM_LEADER_HELP");
		IconHookup( 22, 128, "LEADER_ATLAS", controlTable.Portrait );
		controlTable.BonusDescription:SetText( "" );
		for n = 1, 2 do
			controlTable["B" .. n]:SetHide(true);
			controlTable["BF" .. n]:SetHide(true);
		end
	end

	for _, code in ipairs(ktCivs) do
		if code ~= g_CurrentCode then
			local civ = GameInfo.Civilizations[ktCivTypes[code]];
			local leader = LeaderFor(code);
			local controlTable = {};
			ContextPtr:BuildInstanceForControl( "SelectCivInstance", controlTable, Controls.SelectCivStack );
			controlTable.Button:RegisterCallback( Mouse.eLClick, function() SetPlayer(code); ToggleCivSelection(); end);
			controlTable.Description:SetText( Locale.ConvertTextKey( civ.Description ) );
			IconHookup( leader.PortraitIndex, 128, leader.IconAtlas, controlTable.Portrait );
			local textureOffset, textureAtlas = IconLookup( civ.PortraitIndex, 64, civ.IconAtlas );
			if textureOffset ~= nil then
				controlTable.Icon:SetTexture( textureAtlas );
				controlTable.Icon:SetTextureOffset( textureOffset );
				controlTable.IconShadow:SetTexture( textureAtlas );
				controlTable.IconShadow:SetTextureOffset( textureOffset );
			end
			local prim, sec = CivColors(civ);
			controlTable.Icon:SetColor( prim );
			controlTable.TeamColor:SetColor( sec );
			local trait = TraitOf(leader);
			controlTable.BonusDescription:SetText( Locale.ConvertTextKey( trait.Description ));
			controlTable.Title:SetText(string.format("%s (%s)", Locale.ConvertTextKey("TXT_KEY_RANDOM_LEADER_CIV", leader.Description, civ.ShortDescription), Locale.ConvertTextKey(trait.ShortDescription)));
			PopulateUniqueBonuses( controlTable, civ, leader );
		end
	end

	Controls.SelectCivStack:CalculateSize();
	Controls.SelectCivStack:ReprocessAnchoring();
	Controls.SelectCivScrollPanel:CalculateInternalSize();
end

function SetPlayer(code)
	g_CurrentCode = code;
	local modeHelp = Locale.ConvertTextKey((g_Mode == "1942") and "TXT_KEY_WWII_MODE_1942_HELP" or "TXT_KEY_WWII_MODE_1933_HELP");
	if code ~= nil then
		local civ = GameInfo.Civilizations[ktCivTypes[code]];
		local leader = LeaderFor(code);
		IconHookup( leader.PortraitIndex, 128, leader.IconAtlas, Controls.Portrait );
		IconHookup( civ.PortraitIndex, 64, civ.IconAtlas, Controls.IconShadow );
		local trait = TraitOf(leader);
		Controls.BonusDescription:LocalizeAndSetText(trait.Description);
		local title = Locale.ConvertTextKey("TXT_KEY_RANDOM_LEADER_CIV", leader.Description, civ.ShortDescription);
		Controls.Title:SetText(string.format("%s (%s)", title, Locale.ConvertTextKey(trait.ShortDescription)));
		PopulateUniqueBonuses( Controls, civ, leader );
		local key = string.gsub(civ.Type, "CIVILIZATION_WW2_", "TXT_KEY_CIV_WW2_") .. ((g_Mode == "1942") and "_DAWN_1942" or "_DAWN_1933");
		Controls.Quote:SetText(Locale.ConvertTextKey(key) .. "[NEWLINE][NEWLINE]" .. modeHelp);
	else
		Controls.Title:LocalizeAndSetText("TXT_KEY_RANDOM_LEADER");
		IconHookup( 22, 128, "LEADER_ATLAS", Controls.Portrait );
		Controls.BonusDescription:SetText( "" );
		for n = 1, 2 do
			Controls["B" .. n]:SetHide(true);
			Controls["BF" .. n]:SetHide(true);
		end
		Controls.Quote:SetText(Locale.ConvertTextKey("TXT_KEY_WWII_SCENARIO_DESC") .. "[NEWLINE][NEWLINE]" .. modeHelp);
	end
	Controls.MainStack:CalculateSize();
	Controls.MainStack:ReprocessAnchoring();
	Controls.DoMScrollPanel:CalculateInternalSize();
end

Initialize();
