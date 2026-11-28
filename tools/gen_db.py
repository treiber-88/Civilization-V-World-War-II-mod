"""Generates the mod's SQL + leader scene XML from scenario_civs.py.  Usage: python gen_db.py <mod dir>"""
from techs import free_techs
import sys, os
from scenario_civs import (MAJORS, MAJOR_ORDER, LEADERS, LEADER_ORDER, TRAITS, DIALOGUE, DIALOGUE_TYPES, MINORS,
                           MINOR_ORDER, ART)
from scenario_cities import C
from scenario_text import DAWN, DAWN_1942, EXTRA_TEXT

OUT = sys.argv[1]


def q(s):
    return "'" + str(s).replace("'", "''") + "'"


text = {}       # tag -> english


def T(tag, s):
    text[tag] = s
    return tag


# ----------------------------------------------------------------------------------------- rules
rules = ["-- WWII scenario rules: 4 turns per year (3-month turns), calendar starts January 1933",
         "UPDATE Defines SET Value = 1933 WHERE Name = 'START_YEAR';",
         "DELETE FROM GameSpeed_Turns;"]
for sp in ('GAMESPEED_MARATHON', 'GAMESPEED_EPIC', 'GAMESPEED_STANDARD', 'GAMESPEED_QUICK'):
    rules.append(f"INSERT INTO GameSpeed_Turns (GameSpeedType, MonthIncrement, TurnsPerIncrement) VALUES ('{sp}', 3, 2000);")
rules.append("-- the scenario ends on its own schedule (set by the load screen); no space race")
rules.append("UPDATE Victories SET WinsGame = 0 WHERE Type = 'VICTORY_SPACE_RACE';")
rules.append("-- the great powers start with hundreds of buildings; building upkeep is abstracted away (units still cost gold)")
rules.append("UPDATE Buildings SET GoldMaintenance = 0;")
rules.append("-- scenario game option used by the load screen to tell the in-game script which start date was chosen")
rules.append("INSERT INTO GameOptions (Type, Description, Help, \"Default\", Visible) VALUES ('GAMEOPTION_WWII_1942', 'TXT_KEY_WWII_MODE_1942', 'TXT_KEY_WWII_MODE_1942_HELP', 0, 0);")
rules.append("INSERT INTO GameOptions (Type, Description, Help, \"Default\", Visible) VALUES ('GAMEOPTION_WWII_1933', 'TXT_KEY_WWII_OPTION_1933', 'TXT_KEY_WWII_MODE_1933_HELP', 0, 1);")
# visible so a multiplayer host can tick it in the lobby (single player uses the mod's own setup screen)
T('TXT_KEY_WWII_OPTION_1933', 'WWII: start in January 1933 (unticked = December 1942)')
# only the eight WWII powers can be picked or filled in by the game (multiplayer lobby, random AI slots)
rules.append("UPDATE Civilizations SET Playable = 0, AIPlayable = 0 WHERE Type NOT LIKE 'CIVILIZATION_WW2_%' AND Type NOT IN ('CIVILIZATION_MINOR', 'CIVILIZATION_BARBARIAN');")
# boost production for every nation: a hidden +400% production building (was +200%, doubled on request) that the in-game script puts in every
# city (and re-adds after founding/capture), plus triple the production from clearing forests
T('TXT_KEY_BUILDING_WWII_WAR_ECONOMY', 'War Economy')
T('TXT_KEY_BUILDING_WWII_WAR_ECONOMY_HELP', 'Total war: +400% [ICON_PRODUCTION] Production in this city (five times normal production).')
rules += [
    "INSERT INTO BuildingClasses (Type, DefaultBuilding, Description) VALUES ('BUILDINGCLASS_WWII_WAR_ECONOMY', 'BUILDING_WWII_WAR_ECONOMY', 'TXT_KEY_BUILDING_WWII_WAR_ECONOMY');",
    "INSERT INTO Buildings (Type, BuildingClass, Cost, FaithCost, GoldMaintenance, PrereqTech, Description, Help, NeverCapture, NukeImmune, "
    "ConquestProb, HurryCostModifier, GreatWorkCount, IconAtlas, PortraitIndex) VALUES ('BUILDING_WWII_WAR_ECONOMY', "
    "'BUILDINGCLASS_WWII_WAR_ECONOMY', -1, -1, 0, NULL, 'TXT_KEY_BUILDING_WWII_WAR_ECONOMY', 'TXT_KEY_BUILDING_WWII_WAR_ECONOMY_HELP', "
    "1, 1, 0, -1, -1, 'BW_ATLAS_1', 19);",
    "INSERT INTO Building_YieldModifiers (BuildingType, YieldType, Yield) VALUES ('BUILDING_WWII_WAR_ECONOMY', 'YIELD_PRODUCTION', 400);",
    "UPDATE BuildFeatures SET Production = Production * 3 WHERE Production > 0;",
]

# alliance command: the human takes over every AI great power of their bloc (Axis or Allies) at game start
rules.append("INSERT INTO GameOptions (Type, Description, Help, \"Default\", Visible) VALUES ('GAMEOPTION_WWII_ALLIANCE', 'TXT_KEY_WWII_OPTION_ALLIANCE', 'TXT_KEY_WWII_OPTION_ALLIANCE_HELP', 0, 1);")
T('TXT_KEY_WWII_OPTION_ALLIANCE', 'WWII: command your whole alliance (all Axis or all Allied great powers)')
T('TXT_KEY_WWII_OPTION_ALLIANCE_HELP', 'At the start, the cities and armies of every computer-run great power on your side (Germany, Italy, Japan - or the Soviet Union, Britain, the USA, China, France) are handed to you. In multiplayer each bloc goes to its first human player; other humans keep their own nation.')
T('TXT_KEY_WWII_ALLIANCE_OFF', 'Command: my nation')
T('TXT_KEY_WWII_ALLIANCE_ON', 'Command: whole alliance')
# neighbours do not resent each other's nearby cities or troops (no land disputes, no "aggressive posture").
# These are global AI weights - the engine cannot scope them to allies - but enemies are at war anyway.
rules.append("-- no diplomatic anger over nearby cities, border tiles or troops")
for n in ('OPINION_WEIGHT_LAND_FIERCE', 'OPINION_WEIGHT_LAND_STRONG', 'OPINION_WEIGHT_LAND_WEAK',
          'LAND_DISPUTE_DISTANT', 'LAND_DISPUTE_FAR', 'LAND_DISPUTE_CLOSE', 'LAND_DISPUTE_NEIGHBORS',
          'LAND_DISPUTE_EXP_AGGRESSIVE_POSTURE_LOW', 'LAND_DISPUTE_EXP_AGGRESSIVE_POSTURE_MEDIUM',
          'LAND_DISPUTE_EXP_AGGRESSIVE_POSTURE_HIGH', 'LAND_DISPUTE_EXP_AGGRESSIVE_POSTURE_INCREDIBLE',
          'LAND_DISPUTE_PLOT_BUY_AGGRESSIVE_POSTURE_LOW', 'LAND_DISPUTE_PLOT_BUY_AGGRESSIVE_POSTURE_MEDIUM',
          'LAND_DISPUTE_PLOT_BUY_AGGRESSIVE_POSTURE_HIGH', 'LAND_DISPUTE_PLOT_BUY_AGGRESSIVE_POSTURE_INCREDIBLE',
          'EXPANSION_CAPITAL_DISTANCE_AGGRESSIVE_POSTURE_HIGH', 'EXPANSION_CAPITAL_DISTANCE_AGGRESSIVE_POSTURE_MEDIUM',
          'EXPANSION_CAPITAL_DISTANCE_AGGRESSIVE_POSTURE_LOW'):
    rules.append(f"UPDATE Defines SET Value = 0 WHERE Name = '{n}';")
for n in ('MILITARY_AGGRESSIVE_POSTURE_THRESHOLD_INCREDIBLE', 'MILITARY_AGGRESSIVE_POSTURE_THRESHOLD_HIGH',
          'MILITARY_AGGRESSIVE_POSTURE_THRESHOLD_MEDIUM', 'MILITARY_AGGRESSIVE_POSTURE_THRESHOLD_LOW',
          'PLOT_BUYING_POSTURE_INCREDIBLE_THRESHOLD', 'PLOT_BUYING_POSTURE_HIGH_THRESHOLD',
          'PLOT_BUYING_POSTURE_MEDIUM_THRESHOLD', 'PLOT_BUYING_POSTURE_LOW_THRESHOLD'):
    rules.append(f"UPDATE Defines SET Value = 1000000 WHERE Name = '{n}';")

# ----------------------------------------------------------------------------------------- majors
civ = ["-- WWII major powers"]
civ.append("INSERT INTO IconTextureAtlases (Atlas, IconSize, Filename, IconsPerRow, IconsPerColumn) VALUES")
civ.append(",\n".join(f"('WWII_LEADER_ATLAS', {s}, 'WWII_LeaderAtlas_{s}.dds', 4, 4)" for s in (256, 128, 80, 64, 45, 32)) + ";")
for code in MAJOR_ORDER:
    suf, name, short, adj, base, prim, sec, uniques = MAJORS[code]
    ct = 'CIVILIZATION_WW2_' + suf
    col_bg, col_ic = f'COLOR_PLAYER_WW2_{suf}_BACKGROUND', f'COLOR_PLAYER_WW2_{suf}_ICON'
    col_tx = f'COLOR_PLAYER_WW2_{suf}_TEXT'
    tx = tuple(min(1.0, c * 0.6 + 0.4) for c in prim)
    civ.append(f"INSERT INTO Colors (Type, Red, Green, Blue, Alpha) VALUES ('{col_bg}', {prim[0]}, {prim[1]}, {prim[2]}, 1), "
               f"('{col_ic}', {sec[0]}, {sec[1]}, {sec[2]}, 1), ('{col_tx}', {tx[0]:.3f}, {tx[1]:.3f}, {tx[2]:.3f}, 1);")
    civ.append(f"INSERT INTO PlayerColors (Type, PrimaryColor, SecondaryColor, TextColor) VALUES "
               f"('PLAYERCOLOR_WW2_{suf}', '{col_ic}', '{col_bg}', '{col_tx}');")
    lead1 = [k for k in LEADER_ORDER if LEADERS[k][0] == code][-1]   # 1942 leader art for the DoM image
    T(f'TXT_KEY_CIV_WW2_{suf}_DESC', name); T(f'TXT_KEY_CIV_WW2_{suf}_SHORT_DESC', short)
    T(f'TXT_KEY_CIV_WW2_{suf}_ADJECTIVE', adj)
    T(f'TXT_KEY_CIV_WW2_{suf}_DAWN_1933', DAWN[code]); T(f'TXT_KEY_CIV_WW2_{suf}_DAWN_1942', DAWN_1942[code])
    T(f'TXT_KEY_CIV_WW2_{suf}_DAWN', '[COLOR_POSITIVE_TEXT]January 1933:[ENDCOLOR] ' + DAWN[code] + '[NEWLINE][NEWLINE][COLOR_POSITIVE_TEXT]December 1942:[ENDCOLOR] ' + DAWN_1942[code])
    civ.append(
        "INSERT INTO Civilizations (Type, Description, ShortDescription, Adjective, Civilopedia, CivilopediaTag, Strategy, "
        "Playable, AIPlayable, DefaultPlayerColor, ArtDefineTag, ArtStyleType, ArtStyleSuffix, ArtStylePrefix, PortraitIndex, "
        "IconAtlas, AlphaIconAtlas, MapImage, DawnOfManQuote, DawnOfManImage, SoundtrackTag) "
        f"SELECT '{ct}', 'TXT_KEY_CIV_WW2_{suf}_DESC', 'TXT_KEY_CIV_WW2_{suf}_SHORT_DESC', 'TXT_KEY_CIV_WW2_{suf}_ADJECTIVE', "
        f"Civilopedia, CivilopediaTag, Strategy, 1, 1, 'PLAYERCOLOR_WW2_{suf}', ArtDefineTag, ArtStyleType, ArtStyleSuffix, "
        f"ArtStylePrefix, PortraitIndex, IconAtlas, AlphaIconAtlas, MapImage, 'TXT_KEY_CIV_WW2_{suf}_DAWN', "
        f"'WWII_{lead1}_DOM.dds', SoundtrackTag FROM Civilizations WHERE Type = '{base}';")
    for tbl, cols in (('Civilization_FreeBuildingClasses', 'BuildingClassType'), ('Civilization_FreeTechs', 'TechType'),
                      ('Civilization_FreeUnits', 'UnitClassType, UnitAIType, Count'), ('Civilization_Religions', 'ReligionType'),
                      ('Civilization_SpyNames', 'SpyName')):
        civ.append(f"INSERT INTO {tbl} (CivilizationType, {cols}) SELECT '{ct}', {cols} FROM {tbl} WHERE CivilizationType = '{base}';")
    # starting techs granted silently by the game itself (Lua-granted techs each raise a 'researched' notification)
    civ.append(f"DELETE FROM Civilization_FreeTechs WHERE CivilizationType = '{ct}';")
    civ.append(f"INSERT INTO Civilization_FreeTechs (CivilizationType, TechType) VALUES " +
               ", ".join(f"('{ct}', '{t}')" for t in free_techs(code)) + ";")
    for ucls, unit in uniques:
        civ.append(f"INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType) VALUES ('{ct}', '{ucls}', '{unit}');")
    names = [c[0] for c in C if c[3] == code or c[4] == code]
    for n in names:
        civ.append(f"INSERT INTO Civilization_CityNames (CivilizationType, CityName) VALUES ('{ct}', {q(n)});")
    # trait
    tname, tdesc, cols, promos = TRAITS[code]
    cols = dict(cols, PopulationUnhappinessModifier=-80, CityUnhappinessModifier=-80)   # scenario: vast empires stay governable
    tt = f'TRAIT_WW2_{suf}'
    T(f'TXT_KEY_{tt}', tdesc); T(f'TXT_KEY_{tt}_SHORT', tname)
    cn = ', '.join(cols.keys()); cv = ', '.join(str(v) for v in cols.values())
    civ.append(f"INSERT INTO Traits (Type, Description, ShortDescription, {cn}) VALUES ('{tt}', 'TXT_KEY_{tt}', 'TXT_KEY_{tt}_SHORT', {cv});")
    for uc, pr in promos:
        civ.append(f"INSERT INTO Trait_FreePromotionUnitCombats (TraitType, UnitCombatType, PromotionType) VALUES ('{tt}', '{uc}', '{pr}');")

PERSONALITY = ('VictoryCompetitiveness, WonderCompetitiveness, MinorCivCompetitiveness, Boldness, DiploBalance, WarmongerHate, '
               'WorkAgainstWillingness, WorkWithWillingness, DenounceWillingness, DoFWillingness, Loyalty, Neediness, '
               'Forgiveness, Chattiness, Meanness')
for i, k in enumerate(LEADER_ORDER):
    code, disp, wiki, base, bio = LEADERS[k]
    suf = MAJORS[code][0]
    lt = f'LEADER_WW2_{k}'
    T(f'TXT_KEY_{lt}', disp); T(f'TXT_KEY_{lt}_PEDIA', bio)
    civ.append(f"INSERT INTO Leaders (Type, Description, Civilopedia, ArtDefineTag, PortraitIndex, IconAtlas, {PERSONALITY}) "
               f"SELECT '{lt}', 'TXT_KEY_{lt}', 'TXT_KEY_{lt}_PEDIA', 'WWII_{k}_Scene.xml', {i}, 'WWII_LEADER_ATLAS', {PERSONALITY} "
               f"FROM Leaders WHERE Type = '{base}';")
    for tbl, cols in (('Leader_Flavors', 'FlavorType, Flavor'), ('Leader_MajorCivApproachBiases', 'MajorCivApproachType, Bias'),
                      ('Leader_MinorCivApproachBiases', 'MinorCivApproachType, Bias')):
        civ.append(f"INSERT INTO {tbl} (LeaderType, {cols}) SELECT '{lt}', {cols} FROM {tbl} WHERE LeaderType = '{base}';")
    civ.append(f"INSERT INTO Leader_Traits (LeaderType, TraitType) VALUES ('{lt}', 'TRAIT_WW2_{suf}');")
    civ.append(f"INSERT INTO Civilization_Leaders (CivilizationType, LeaderheadType) VALUES ('CIVILIZATION_WW2_{suf}', '{lt}');")
    for key, rtype in DIALOGUE_TYPES.items():
        tag = f'TXT_KEY_{lt}_{key}_1'
        T(tag, DIALOGUE[k][key])
        civ.append(f"INSERT INTO Diplomacy_Responses (LeaderType, ResponseType, Response, Bias) VALUES ('{lt}', '{rtype}', '{tag}', 1);")
    with open(os.path.join(OUT, f'WWII_{k}_Scene.xml'), 'w', encoding='utf-8') as f:
        f.write(f'<?xml version="1.0" encoding="utf-8"?>\n<LeaderScene FallbackImage="WWII_{k}_Scene.dds">\n</LeaderScene>\n')

# personality tweaks: the 1942 belligerents are warlike, the 1933 civilian leaders are not
civ.append("UPDATE Leaders SET Boldness = 9, Meanness = 9, WarmongerHate = 3 WHERE Type IN ('LEADER_WW2_HITLER', 'LEADER_WW2_TOJO');")
civ.append("UPDATE Leaders SET Boldness = 8, Meanness = 8 WHERE Type IN ('LEADER_WW2_STALIN', 'LEADER_WW2_MUSSOLINI');")
civ.append("UPDATE Leaders SET Boldness = 3, Meanness = 3, WarmongerHate = 9 WHERE Type IN ('LEADER_WW2_MACDONALD', 'LEADER_WW2_SAITO', 'LEADER_WW2_DALADIER');")

# ----------------------------------------------------------------------------------------- minors
mi = ["-- Replace every city-state with the 41 historical minor nations of 1933-1942",
      "DELETE FROM MinorCivilization_CityNames;", "DELETE FROM MinorCivilization_Flavors;", "DELETE FROM MinorCivilizations;"]
for i, code in enumerate(MINOR_ORDER):
    suf, name, adj, trait, color, art, alt = MINORS[code]
    st, sx, sp = ART[art]
    mt = f'MINOR_CIV_WW2_{suf}'
    T(f'TXT_KEY_{mt}', name); T(f'TXT_KEY_{mt}_ADJ', adj)
    T(f'TXT_KEY_{mt}_PEDIA', f'{name} during the years 1933-1945.')
    mi.append("INSERT INTO MinorCivilizations (ID, Type, Description, ShortDescription, Adjective, Civilopedia, ArtDefineTag, "
              "DefaultPlayerColor, ArtStyleType, ArtStyleSuffix, ArtStylePrefix, MinorCivTrait) VALUES "
              f"({i}, '{mt}', 'TXT_KEY_{mt}', 'TXT_KEY_{mt}', 'TXT_KEY_{mt}_ADJ', 'TXT_KEY_{mt}_PEDIA', 'ART_DEF_CIVILIZATION_MINOR', "
              f"'{color}', '{st}', '{sx}', '{sp}', 'MINOR_TRAIT_{trait}');")
    for c in C:
        if c[3] == code or c[4] == code:
            mi.append(f"INSERT INTO MinorCivilization_CityNames (MinorCivType, CityName) VALUES ('{mt}', {q(c[0])});")

# ----------------------------------------------------------------------------------------- text
T('TXT_KEY_MAP_WWII_EARTH', 'WWII Earth')
T('TXT_KEY_MAP_WWII_EARTH_HELP', 'Mercator world map (180x100) generated from NASA Blue Marble and SRTM elevation data.')
T('TXT_KEY_WWII_SCENARIO_TITLE', 'World War II')
T('TXT_KEY_WWII_SCENARIO_DESC', 'The Second World War, starting in January 1933 or December 1942. Eight great powers, 41 minor nations, historical cities and armies. 4 turns per year.')
for tag, s in EXTRA_TEXT.items():
    T(tag, s)
tx = ["-- English text"]
for tag, s in text.items():
    tx.append(f"INSERT OR REPLACE INTO Language_en_US (Tag, Text) VALUES ('{tag}', {q(s)});")

for fn, lines in (('WWII_Rules.sql', rules), ('WWII_Civs.sql', civ), ('WWII_Minors.sql', mi), ('WWII_Text.sql', tx)):
    with open(os.path.join(OUT, fn), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
print('wrote SQL:', len(civ), len(mi), len(tx), 'lines')
