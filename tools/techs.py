"""Technologies each nation starts with, per start date.  Shared by gen_db.py (Civilization_FreeTechs:
granted silently by the game at start) and gen_lua.py (only the remainder is granted by Lua).
Reads the tech tree from validated.db (built by validate_db.py)."""
import os, sqlite3
from scenario_civs import MAJOR_ORDER

_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validated.db')
if not os.path.exists(_DB):
    raise SystemExit('validated.db missing: run  python validate_db.py "../WWII Scenario"  first')
db = sqlite3.connect(_DB)


def tech_closure(techs):
    out = set()
    stack = list(techs)
    while stack:
        t = stack.pop()
        if t in out:
            continue
        out.add(t)
        for p, in db.execute('SELECT PrereqTech FROM Technology_PrereqTechs WHERE TechType=?', (t,)):
            stack.append(p)
    return out


ALL_TO_INDUSTRIAL = [t for t, e in db.execute('SELECT Type, Era FROM Technologies') if e in
                     ('ERA_ANCIENT', 'ERA_CLASSICAL', 'ERA_MEDIEVAL', 'ERA_RENAISSANCE', 'ERA_INDUSTRIAL')]
T33_MAJOR = ['TECH_REFRIGERATION', 'TECH_RADIO', 'TECH_REPLACEABLE_PARTS', 'TECH_FLIGHT', 'TECH_RAILROAD',
             'TECH_COMBUSTION', 'TECH_ELECTRONICS', 'TECH_BALLISTICS']
T33_CHN = ['TECH_REPLACEABLE_PARTS', 'TECH_RAILROAD', 'TECH_RADIO', 'TECH_FLIGHT']
T42_MAJOR = T33_MAJOR + ['TECH_PLASTIC', 'TECH_RADAR', 'TECH_COMBINED_ARMS']
T42_CHN = T33_CHN + ['TECH_REFRIGERATION', 'TECH_COMBUSTION', 'TECH_PLASTIC', 'TECH_BALLISTICS']
TECHS = {
    '1933': {c: sorted(tech_closure(ALL_TO_INDUSTRIAL + (T33_CHN if c == 'CHN' else T33_MAJOR))) for c in MAJOR_ORDER},
    '1942': {c: sorted(tech_closure(ALL_TO_INDUSTRIAL + (T42_CHN if c == 'CHN' else T42_MAJOR))) for c in MAJOR_ORDER},
}
for c in ('USA', 'GBR', 'JPN'):
    TECHS['1942'][c] = sorted(tech_closure(TECHS['1942'][c] + ['TECH_PENICILIN']))
TECHS['1942']['USA'] = sorted(tech_closure(TECHS['1942']['USA'] + ['TECH_ATOMIC_THEORY']))
MINOR_TECHS = {
    '1933': {'EU': sorted(tech_closure(ALL_TO_INDUSTRIAL + ['TECH_REPLACEABLE_PARTS', 'TECH_RAILROAD'])),
             'OTHER': sorted(tech_closure([t for t in ALL_TO_INDUSTRIAL if t not in ('TECH_ELECTRICITY', 'TECH_DYNAMITE', 'TECH_BIOLOGY')]))},
    '1942': {'EU': sorted(tech_closure(ALL_TO_INDUSTRIAL + ['TECH_REPLACEABLE_PARTS', 'TECH_RAILROAD', 'TECH_FLIGHT', 'TECH_RADIO',
                                                            'TECH_COMBUSTION', 'TECH_BALLISTICS', 'TECH_PLASTIC'])),
             'OTHER': sorted(tech_closure(ALL_TO_INDUSTRIAL + ['TECH_REPLACEABLE_PARTS', 'TECH_RAILROAD']))},
}


def free_techs(civ):
    """techs every start date shares: given through Civilization_FreeTechs (no notifications)"""
    return sorted(set(TECHS['1933'][civ]) & set(TECHS['1942'][civ]))
