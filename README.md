# World War II (1933 / 1942) — Civilization V scenario mod

Requires **Civilization V with Gods & Kings and Brave New World**.

## How to play
1. The mod is installed at `Documents\My Games\Sid Meier's Civilization 5\MODS\WWII Scenario (v 1)`.
   To reinstall, copy the `WWII Scenario` folder there (leave out `preview\` and `*.npz`).
2. Start Civilization V → **Mods** → enable **World War II (1933 / 1942)** → Next.
3. Pick **World War II**. Choose the start date (**December 1942** is selected by default; **January 1933** is the alternative), your nation and the difficulty, then Start.
4. Optional: click **Command: my nation** to switch it to **Command: whole alliance**. Every computer-run great power on your side is then handed to you at the start, with all its cities and units. Pick Germany, Italy or Japan to command the Axis, or any of the other five to command the Allies.

## Multiplayer
Every player needs the mod installed (same version) plus Gods & Kings and Brave New World.

**Every player must first unhide the Multiplayer button.** Since a patch, Civ V hides the **Multiplayer** button on the Mods screen for every mod, and a mod can't change that menu. Each player edits one game file:
- Windows: `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization V\Assets\UI\FrontEnd\Modding\ModsMenu.lua`
- Mac (Steam): Steam → right-click *Civilization V* → Manage → Browse local files → right-click the app → Show Package Contents → find `UI/FrontEnd/Modding/ModsMenu.lua` inside `Contents` (the exact folder path differs between versions)

Near the end of the file, change `Controls.MultiPlayerButton:SetHide(true);` to `-- Controls.MultiPlayerButton:SetHide(true);` and save. Steam's "Verify integrity of game files" undoes this. On this PC it's already done, and the untouched file is kept next to it as `ModsMenu.lua.original`.

1. Main menu → **Mods** → enable **World War II (1933 / 1942)** → **Multiplayer** → host a game (Internet or LAN).
2. In the lobby set:
   - **Map type:** WWII Earth. **Map size:** Huge.
   - **Players:** exactly 8 major civs, humans plus AI. Only the eight WWII powers can be picked, and each must appear once.
   - **City-States:** 41 (the maximum).
   - **Game options:** tick **"WWII: start in January 1933"** for the 1933 game. Leave it unticked for December 1942.
   - Tick **"WWII: command your whole alliance"** to hand each bloc's computer-run great powers to that bloc's first human player (lowest slot). A second human on the same side keeps their own nation.
   - Also tick No Barbarians, No Ancient Ruins and No City Razing, and turn off the Science, Culture and Diplomatic victories.
   - Max turns: 92 (1933) or 40 (1942).
   The single-player setup screen sets all of these automatically. The multiplayer lobby can't, so the host has to.
3. If a player picks the "wrong" leader for the date (e.g. Churchill in 1933), the mod switches to the right one when the game starts.

The setup script runs identically on every machine. Turn events run through `GameEvents.PlayerDoTurn`, so they stay in step across players. None of this has been tested in a real multiplayer game yet.

## The two start dates

| | January 1933 | December 1942 |
|---|---|---|
| Germany | Adolf Hitler | Adolf Hitler |
| Soviet Union | Joseph Stalin | Joseph Stalin |
| United States | Franklin D. Roosevelt | Franklin D. Roosevelt |
| Great Britain | Ramsay MacDonald | Winston Churchill |
| Italy | Benito Mussolini | Benito Mussolini |
| Nationalist China | Chiang Kai-shek | Chiang Kai-shek |
| Japan | Saito Makoto | Hideki Tojo |
| France | Édouard Daladier | Charles de Gaulle (Free France, capital Brazzaville) |
| Wars at start | none | Germany, Italy and Japan at war with the USSR, Britain, the US, China and Free France. Japan and the USSR stay at peace (1941 neutrality pact). These wars can't be ended by treaty before December 1944. |
| Special rule | The Soviet Union is forced into war in a secret year between 1945 and 1950 if it hasn't gone to war by then. Its target is Germany, or else the next power still alive. | Axis minors (Finland, Romania, Hungary, Bulgaria, Croatia, Slovakia, Thailand) start allied to Germany or Japan and at war with the Allies. |
| Ends | January 1956 (92 turns) | December 1952 (40 turns) |

- **4 turns = 1 year.** Each turn is 3 months, and the top bar shows the month and year.
- **Units** are the WWII-era units of Civ V/BNW: Great War Infantry, Infantry, Machine Gun, Artillery, AA and AT guns, Landship, Tank, Paratrooper, Marine, Cavalry, Triplane, WWI Bomber, Fighter, Bomber, Destroyer, Battleship, Carrier and Submarine. Nation uniques: Panzer (Germany), Cossack (USSR), B-17 (USA), Zero (Japan), Foreign Legion (France).
- **Armies:** about 170 units in 1933 and 360 in December 1942. Each sits on its historical position: the Leningrad siege, the Stalingrad pocket and Soviet ring, Operation Winter Storm, the Don front, the Caucasus, Tunisia, the Buerat line, Malta, the Atlantic wolfpacks, Guadalcanal, Buna, Rabaul, Truk, Burma, the Chinese war zones and the Kwantung Army. In 1942 the AI's starting units get 10 XP.
- **Cities:** about 350 of them (352 in 1933, 347 in 1942), at their real locations. The owner of each city follows the date (e.g. Paris is French in 1933 and German in 1942). Borders, railways in industrial heartlands, roads elsewhere, farms, mines and resource improvements are laid down at game start.
- **Minor nations:** 41 city-states (Poland, Czechoslovakia, Spain, Sweden, Turkey, Brazil and so on). Those that no longer exist in 1942 are removed, and Czechoslovakia and Yugoslavia continue as Slovakia and Croatia.

## Scenario rules (balance)
- Building gold upkeep is 0. Unit upkeep still applies.
- Every leader's trait reduces unhappiness from cities and population by 80%. Without this the empires would collapse on turn 1.
- Starting armies never begin short of oil, coal and other strategic resources: any shortfall is added to stock at setup.
- The whole map starts explored in both modes. In 1942 the Axis members can't fight each other, nor can the Allies, until December 1944. Any missing Axis-vs-Allies war is declared again on turns 1–2 as a safety net.
- Starting techs come through `Civilization_FreeTechs` (generated by `tools/techs.py`), so the game grants them without notifications. Only the 3–5 extra techs of 1942 are given by Lua.
- **Production is boosted for every nation, city-states included.** Every city has a hidden *War Economy* building (+400% production, so five times normal). The script re-adds it each turn to newly founded or captured cities. Clearing a forest gives 60 production instead of 20.
- Every city of the great powers starts the game building infantry, a tank or an aircraft. Cities of size 5 and up rotate through the three; smaller cities build infantry. Players (and the AI) can change it freely.
- In 1942 four US 8th Air Force B-17 groups are based in English cities (London and Birmingham).
- The Channel, the Irish Sea and the Strait of Gibraltar are kept open by `tools/straits.py`. The map build fails if Britain, Ireland, France, Spain and Africa ever touch.
- **Nations don't resent nearby cities or troops.** Land disputes, "you settled near us" and "your troops are on our border" are all switched off. This is a global AI setting: the engine can't limit it to allies, but enemies are at war anyway.
- In 1942 the members of each bloc start with a declaration of friendship (if the engine accepts the forced declaration; otherwise it's skipped). Open borders can't be granted by a script in Civ V, so allies must trade it themselves.
- **Alliance command** (optional): absorbed nations' cities are gifted, so there's no resistance and no population loss. Their units, experience and damage are recreated for the commander, their gold is added to the commander's, and the empty nations are then removed. If you take over Japan as Germany, Japanese territory joins Germany's war with the Soviet Union, because a single nation can't be at war and at peace with the same power.
- Barbarians, ancient ruins and city razing are off. The game is won by Domination or Time.

## Map
`WWII_Earth.Civ5Map` is a 180×100 Mercator world (wrapping east–west, 72°N to 55°S). It was generated from NASA's Blue Marble (terrain) and SRTM (elevation) images.

Strategic resources sit at real deposits: oil at Baku, Grozny, Ploiești, Kirkuk, Abadan, Texas, Maracaibo, Borneo and Sumatra; coal in the Ruhr, Silesia, the Donbas and Appalachia; iron at Kiruna, Lorraine, Krivoy Rog and Mesabi; and so on. Luxuries are placed in their real producing regions.

## Folder layout
- `WWII Scenario\` – the mod (what gets installed)
  - `WWII_Main.lua/.xml` – in-game setup and events · `WWII_LoadScreen.lua/.xml` – scenario setup screen
  - `WWII_Data.lua` – generated: cities, territory, railways, units, techs
  - `WWII_*.sql` – civilizations, leaders, traits, 41 minors, calendar, text
  - `Art\` – leader screens, Dawn of Man images and icon atlases (built from the portraits)
  - `TopPanel.lua` – the Brave New World top bar with the WWII calendar added
- `source_assets\portraits` – the original Wikimedia Commons portraits (classic official photographs)
- `source_assets\geo` – the NASA images the map was built from
- `tools\` – the generators. `sh build_all.sh` rebuilds the map, art, SQL and Lua; then run `python gen_modinfo.py "../WWII Scenario"`.
  - Historical data: `scenario_cities.py` (cities and owners), `scenario_units.py` (orders of battle), `scenario_civs.py` (nations, leaders, traits, minors, diplomacy), `scenario_text.py`
  - `validate_db.py` rebuilds the game database from the game's XML and checks the mod's SQL against it.

## Known simplifications
- **The map can't be made bigger.** When a game starts, CivilizationV.exe reserves width × (height + 4) × 48 bytes on its 1 MB stack. A 234×130 map overflowed it and crashed (0xC00000FD). 180×100 needs 0.90 MB, and `geo.py` refuses to build anything above 0.9 MB.
- To keep the map uncluttered, a quarter of each major nation's cities are removed at build time (`thin_cities` in `tools/gen_lua.py`, fraction `THIN_FRACTION`). National capitals of either date and key battle cities in `PROTECT` are never removed.
- At about 2° per tile Europe is dense, so 38 secondary cities that would sit right next to a bigger one are left out (`place_cities.py` prints the list).
- No rivers are drawn on the map.
- Leaders don't change during a game: in 1933 Britain keeps MacDonald and Japan keeps Saito throughout.
- Not yet tested in the running game: the renaming of minors in 1942. If it fails, the game continues with the old names.
