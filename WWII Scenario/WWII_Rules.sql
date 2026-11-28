-- WWII scenario rules: 4 turns per year (3-month turns), calendar starts January 1933
UPDATE Defines SET Value = 1933 WHERE Name = 'START_YEAR';
DELETE FROM GameSpeed_Turns;
INSERT INTO GameSpeed_Turns (GameSpeedType, MonthIncrement, TurnsPerIncrement) VALUES ('GAMESPEED_MARATHON', 3, 2000);
INSERT INTO GameSpeed_Turns (GameSpeedType, MonthIncrement, TurnsPerIncrement) VALUES ('GAMESPEED_EPIC', 3, 2000);
INSERT INTO GameSpeed_Turns (GameSpeedType, MonthIncrement, TurnsPerIncrement) VALUES ('GAMESPEED_STANDARD', 3, 2000);
INSERT INTO GameSpeed_Turns (GameSpeedType, MonthIncrement, TurnsPerIncrement) VALUES ('GAMESPEED_QUICK', 3, 2000);
-- the scenario ends on its own schedule (set by the load screen); no space race
UPDATE Victories SET WinsGame = 0 WHERE Type = 'VICTORY_SPACE_RACE';
-- the great powers start with hundreds of buildings; building upkeep is abstracted away (units still cost gold)
UPDATE Buildings SET GoldMaintenance = 0;
-- scenario game option used by the load screen to tell the in-game script which start date was chosen
INSERT INTO GameOptions (Type, Description, Help, "Default", Visible) VALUES ('GAMEOPTION_WWII_1942', 'TXT_KEY_WWII_MODE_1942', 'TXT_KEY_WWII_MODE_1942_HELP', 0, 0);
INSERT INTO GameOptions (Type, Description, Help, "Default", Visible) VALUES ('GAMEOPTION_WWII_1933', 'TXT_KEY_WWII_OPTION_1933', 'TXT_KEY_WWII_MODE_1933_HELP', 0, 1);
UPDATE Civilizations SET Playable = 0, AIPlayable = 0 WHERE Type NOT LIKE 'CIVILIZATION_WW2_%' AND Type NOT IN ('CIVILIZATION_MINOR', 'CIVILIZATION_BARBARIAN');
INSERT INTO BuildingClasses (Type, DefaultBuilding, Description) VALUES ('BUILDINGCLASS_WWII_WAR_ECONOMY', 'BUILDING_WWII_WAR_ECONOMY', 'TXT_KEY_BUILDING_WWII_WAR_ECONOMY');
INSERT INTO Buildings (Type, BuildingClass, Cost, FaithCost, GoldMaintenance, PrereqTech, Description, Help, NeverCapture, NukeImmune, ConquestProb, HurryCostModifier, GreatWorkCount, IconAtlas, PortraitIndex) VALUES ('BUILDING_WWII_WAR_ECONOMY', 'BUILDINGCLASS_WWII_WAR_ECONOMY', -1, -1, 0, NULL, 'TXT_KEY_BUILDING_WWII_WAR_ECONOMY', 'TXT_KEY_BUILDING_WWII_WAR_ECONOMY_HELP', 1, 1, 0, -1, -1, 'BW_ATLAS_1', 19);
INSERT INTO Building_YieldModifiers (BuildingType, YieldType, Yield) VALUES ('BUILDING_WWII_WAR_ECONOMY', 'YIELD_PRODUCTION', 400);
UPDATE BuildFeatures SET Production = Production * 3 WHERE Production > 0;
INSERT INTO GameOptions (Type, Description, Help, "Default", Visible) VALUES ('GAMEOPTION_WWII_ALLIANCE', 'TXT_KEY_WWII_OPTION_ALLIANCE', 'TXT_KEY_WWII_OPTION_ALLIANCE_HELP', 0, 1);
-- no diplomatic anger over nearby cities, border tiles or troops
UPDATE Defines SET Value = 0 WHERE Name = 'OPINION_WEIGHT_LAND_FIERCE';
UPDATE Defines SET Value = 0 WHERE Name = 'OPINION_WEIGHT_LAND_STRONG';
UPDATE Defines SET Value = 0 WHERE Name = 'OPINION_WEIGHT_LAND_WEAK';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_DISTANT';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_FAR';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_CLOSE';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_NEIGHBORS';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_EXP_AGGRESSIVE_POSTURE_LOW';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_EXP_AGGRESSIVE_POSTURE_MEDIUM';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_EXP_AGGRESSIVE_POSTURE_HIGH';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_EXP_AGGRESSIVE_POSTURE_INCREDIBLE';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_PLOT_BUY_AGGRESSIVE_POSTURE_LOW';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_PLOT_BUY_AGGRESSIVE_POSTURE_MEDIUM';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_PLOT_BUY_AGGRESSIVE_POSTURE_HIGH';
UPDATE Defines SET Value = 0 WHERE Name = 'LAND_DISPUTE_PLOT_BUY_AGGRESSIVE_POSTURE_INCREDIBLE';
UPDATE Defines SET Value = 0 WHERE Name = 'EXPANSION_CAPITAL_DISTANCE_AGGRESSIVE_POSTURE_HIGH';
UPDATE Defines SET Value = 0 WHERE Name = 'EXPANSION_CAPITAL_DISTANCE_AGGRESSIVE_POSTURE_MEDIUM';
UPDATE Defines SET Value = 0 WHERE Name = 'EXPANSION_CAPITAL_DISTANCE_AGGRESSIVE_POSTURE_LOW';
UPDATE Defines SET Value = 1000000 WHERE Name = 'MILITARY_AGGRESSIVE_POSTURE_THRESHOLD_INCREDIBLE';
UPDATE Defines SET Value = 1000000 WHERE Name = 'MILITARY_AGGRESSIVE_POSTURE_THRESHOLD_HIGH';
UPDATE Defines SET Value = 1000000 WHERE Name = 'MILITARY_AGGRESSIVE_POSTURE_THRESHOLD_MEDIUM';
UPDATE Defines SET Value = 1000000 WHERE Name = 'MILITARY_AGGRESSIVE_POSTURE_THRESHOLD_LOW';
UPDATE Defines SET Value = 1000000 WHERE Name = 'PLOT_BUYING_POSTURE_INCREDIBLE_THRESHOLD';
UPDATE Defines SET Value = 1000000 WHERE Name = 'PLOT_BUYING_POSTURE_HIGH_THRESHOLD';
UPDATE Defines SET Value = 1000000 WHERE Name = 'PLOT_BUYING_POSTURE_MEDIUM_THRESHOLD';
UPDATE Defines SET Value = 1000000 WHERE Name = 'PLOT_BUYING_POSTURE_LOW_THRESHOLD';
