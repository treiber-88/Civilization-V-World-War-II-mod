"""Builds an approximate Civ V (Brave New World) database in SQLite from the game's XML and runs the mod SQL on it.
Usage: python validate_db.py <mod dir>"""
import sys, os, glob, sqlite3, re
import xml.etree.ElementTree as ET

G = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization V/Assets"
MOD = sys.argv[1]
db = sqlite3.connect(':memory:')
schemas = {}


def coltype(t):
    return {'integer': 'INTEGER', 'boolean': 'BOOLEAN', 'float': 'FLOAT', 'text': 'TEXT'}.get((t or 'text').lower(), 'TEXT')


def load(path, data=True):
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return
    if root.tag != 'GameData':
        return
    for el in root:
        if el.tag == 'Table':
            name = el.get('name')
            if name in schemas:
                continue
            cols = []
            for c in el.findall('Column'):
                d = f'"{c.get("name")}" {coltype(c.get("type"))}'
                if c.get('primarykey') == 'true':
                    d += ' PRIMARY KEY'
                    if c.get('autoincrement') == 'true':
                        d += ' AUTOINCREMENT'
                if c.get('unique') == 'true':
                    d += ' UNIQUE'
                if c.get('default') is not None:
                    d += f" DEFAULT '{c.get('default')}'"
                cols.append(d)
            if not cols:
                continue
            schemas[name] = [c.get('name') for c in el.findall('Column')]
            db.execute(f'CREATE TABLE IF NOT EXISTS "{name}" ({", ".join(cols)})')
    if not data:
        return
    for el in root:
        if el.tag == 'Table' or el.tag not in schemas:
            continue
        for row in el:
            if row.tag == 'Row':
                vals = dict(row.attrib)
                for c in row:
                    vals[c.tag] = c.text
                vals = {k: v for k, v in vals.items() if k in schemas[el.tag]}
                if 'ID' in schemas[el.tag] and 'ID' not in vals and 'Type' in vals:
                    pass
                if vals:
                    ks = ', '.join(f'"{k}"' for k in vals)
                    db.execute(f'INSERT OR IGNORE INTO "{el.tag}" ({ks}) VALUES ({",".join("?" * len(vals))})', list(vals.values()))
            elif row.tag == 'Delete':
                if row.attrib:
                    w = ' AND '.join(f'"{k}" = ?' for k in row.attrib)
                    db.execute(f'DELETE FROM "{el.tag}" WHERE {w}', list(row.attrib.values()))
                else:
                    db.execute(f'DELETE FROM "{el.tag}"')


files = glob.glob(G + '/DLC/Expansion2/Gameplay/XML/**/*.xml', recursive=True) + glob.glob(G + '/DLC/Expansion/Gameplay/XML/**/*.xml', recursive=True) + glob.glob(G + '/Gameplay/XML/**/*.xml', recursive=True)
for f in files:
    load(f, False)
for f in files:
    load(f)
db.execute('CREATE TABLE IF NOT EXISTS Language_en_US (ID INTEGER PRIMARY KEY, Tag TEXT UNIQUE, Text TEXT, Gender TEXT, Plurality TEXT)')
print('tables', len(schemas))
for t in ('Civilizations', 'Leaders', 'Units', 'Technologies', 'MinorCivilizations', 'Traits', 'Diplomacy_Responses'):
    print(' ', t, db.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0])

errors = 0
for fn in ('WWII_Rules.sql', 'WWII_Civs.sql', 'WWII_Minors.sql', 'WWII_Text.sql'):
    sql = open(os.path.join(MOD, fn), encoding='utf-8').read()
    stmts = [s for s in re.split(r';\s*\n', sql) if s.strip() and not s.strip().startswith('--') or ('\n' in s.strip() and not all(l.startswith('--') for l in s.strip().split('\n')))]
    for s in stmts:
        s2 = '\n'.join(l for l in s.split('\n') if not l.strip().startswith('--')).strip()
        if not s2:
            continue
        try:
            cur = db.execute(s2)
            if s2.upper().startswith('INSERT') and 'SELECT' in s2.upper() and cur.rowcount == 0 and 'Civilization_' not in s2 and 'Leader_' not in s2:
                print('WARN 0 rows:', s2[:150])
        except Exception as e:
            errors += 1
            print('ERROR', fn, e, '\n   ', s2[:200])
print('errors', errors)

# integrity checks
for ct, in db.execute("SELECT Type FROM Civilizations WHERE Type LIKE 'CIVILIZATION_WW2_%'"):
    n = db.execute('SELECT COUNT(*) FROM Civilization_FreeBuildingClasses WHERE CivilizationType=?', (ct,)).fetchone()[0]
    l = db.execute('SELECT COUNT(*) FROM Civilization_Leaders WHERE CivilizationType=?', (ct,)).fetchone()[0]
    print(ct, 'free bldg', n, 'leaders', l)
for lt, in db.execute("SELECT Type FROM Leaders WHERE Type LIKE 'LEADER_WW2_%'"):
    f = db.execute('SELECT COUNT(*) FROM Leader_Flavors WHERE LeaderType=?', (lt,)).fetchone()[0]
    print(lt, 'flavors', f, db.execute('SELECT Boldness, IconAtlas, PortraitIndex FROM Leaders WHERE Type=?', (lt,)).fetchone())
print('minors', db.execute('SELECT MIN(ID), MAX(ID), COUNT(*) FROM MinorCivilizations').fetchone())
# every text key referenced exists
missing = set()
for t, cols in (('Civilizations', ('Description', 'ShortDescription', 'Adjective', 'DawnOfManQuote')), ('Leaders', ('Description', 'Civilopedia')),
                ('MinorCivilizations', ('Description', 'Adjective')), ('Traits', ('Description', 'ShortDescription'))):
    for c in cols:
        for v, in db.execute(f"SELECT {c} FROM {t} WHERE Type LIKE '%WW2%'"):
            if v and not db.execute('SELECT 1 FROM Language_en_US WHERE Tag=?', (v,)).fetchone():
                missing.add(v)
print('missing text', missing)
db.commit()
bk = sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validated.db'))
db.backup(bk)
