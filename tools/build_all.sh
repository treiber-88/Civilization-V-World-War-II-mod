#!/bin/sh
# Rebuilds every generated file of the mod. Run from the tools folder.
set -e
GEO=../source_assets/geo
MOD="../WWII Scenario"
python makemap.py $GEO "$MOD/WWII_Earth.Civ5Map"
for pass in 1 2 3; do            # island cities turn sea tiles into land; repeat until the placement settles
  python place_cities.py
  python makemap.py $GEO "$MOD/WWII_Earth.Civ5Map"
done
[ -f validated.db ] || python validate_db.py "$MOD" >/dev/null   # techs.py reads the tech tree from it
python build_art.py ../source_assets/portraits "$MOD/Art"
python gen_db.py "$MOD"
python validate_db.py "$MOD" | grep -E "errors|missing|WARN|ERROR"
python gen_lua.py "$MOD"
