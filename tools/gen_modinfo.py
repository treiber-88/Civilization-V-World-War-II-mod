"""Writes the .modinfo (with MD5s) for the mod folder.  Usage: python gen_modinfo.py <mod dir>"""
import sys, os, hashlib
MOD = sys.argv[1]
GUID = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'MOD_GUID.txt')).read().strip()
VERSION = 1
IMPORT_EXT = {'.civ5map', '.dds', '.lua'}
NO_IMPORT = {'WWII_Main.lua', 'WWII_Main.xml', 'WWII_LoadScreen.lua', 'WWII_LoadScreen.xml'}   # the map is imported so the multiplayer lobby lists it
files = []
for root, _, fs in os.walk(MOD):
    if 'preview' in root:
        continue
    for f in sorted(fs):
        if f.endswith(('.modinfo', '.npz', '.json', '.md', '.txt')):
            continue
        full = os.path.join(root, f)
        rel = os.path.relpath(full, MOD).replace('/', chr(92))
        md5 = hashlib.md5(open(full, 'rb').read()).hexdigest().upper()
        imp = 0 if f in NO_IMPORT or f.endswith('.sql') else (1 if os.path.splitext(f)[1].lower() in IMPORT_EXT or f.endswith('_Scene.xml') else 0)
        files.append(f'    <File md5="{md5}" import="{imp}">{rel}</File>')
xml = f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="{GUID}" version="{VERSION}">
  <Properties>
    <Name>World War II (1933 / 1942)</Name>
    <Stability>Beta</Stability>
    <Teaser>The Second World War from January 1933 or December 1942.</Teaser>
    <Description>Two start dates on a 180x100 Mercator Earth: January 1933 (Hitler takes power, the world at peace, the Soviet Union must go to war between 1945 and 1950) and December 1942 (Stalingrad, El Alamein, Torch, Guadalcanal - every historical belligerent already at war). Eight great powers with historical leaders, 41 minor nations, 400+ historically placed cities and the armies, fleets and air forces of each date. One year = 4 turns.</Description>
    <Authors>Civilization V WWII project</Authors>
    <HideSetupGame>1</HideSetupGame>
    <AffectsSavedGames>1</AffectsSavedGames>
    <MinCompatibleSaveVersion>0</MinCompatibleSaveVersion>
    <SupportsSinglePlayer>1</SupportsSinglePlayer>
    <SupportsMultiplayer>1</SupportsMultiplayer>
    <SupportsHotSeat>0</SupportsHotSeat>
    <SupportsMac>1</SupportsMac>
    <ReloadAudioSystem>0</ReloadAudioSystem>
    <ReloadLandmarkSystem>0</ReloadLandmarkSystem>
    <ReloadStrategicViewSystem>1</ReloadStrategicViewSystem>
    <ReloadUnitSystem>0</ReloadUnitSystem>
  </Properties>
  <Dependencies>
    <Dlc id="8871E748-29A4-4910-8C57-8C99E32D0167" minversion="0" maxversion="999" />
    <Dlc id="6DA07636-4123-4018-B643-6575B4EC336B" minversion="0" maxversion="999" />
  </Dependencies>
  <References />
  <Blocks />
  <Files>
{chr(10).join(files)}
  </Files>
  <Actions>
    <OnModActivated>
      <UpdateDatabase>WWII_Rules.sql</UpdateDatabase>
      <UpdateDatabase>WWII_Civs.sql</UpdateDatabase>
      <UpdateDatabase>WWII_Minors.sql</UpdateDatabase>
      <UpdateDatabase>WWII_Text.sql</UpdateDatabase>
    </OnModActivated>
  </Actions>
  <EntryPoints>
    <EntryPoint type="Custom" file="WWII_LoadScreen.xml">
      <Name>TXT_KEY_WWII_SCENARIO_TITLE</Name>
      <Description>TXT_KEY_WWII_SCENARIO_DESC</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="WWII_Main.xml">
      <Name>WWII Scenario</Name>
      <Description>Builds the 1933/1942 world and runs the historical events</Description>
    </EntryPoint>
  </EntryPoints>
</Mod>
'''
open(os.path.join(MOD, f'WWII Scenario (v {VERSION}).modinfo'), 'w', encoding='utf-8').write(xml)
print('modinfo with', len(files), 'files')
