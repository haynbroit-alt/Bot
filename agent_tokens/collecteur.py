"""COLLECTEUR continu des nouveaux tokens Solana (lecture seule, aucune transaction).
Boucle : (1) liste les pools récents (GeckoTerminal new_pools), (2) pour chaque pool prend des instantanés à âges fixes (5,10,15,20,30,45,60,90,120,180,240,360,720,1440 min)
via pools/multi (30 pools par appel), (3) enrichit chaque token par l'audit blockchain Jupiter (détenteurs, autorités, score organique) vers 8-15 min de vie.
Base SQLite : agent_tokens/donnees/tokens.db. Débit limité à ~22 appels/min (limite gratuite 30). Aucune sélection : tous les pools listés sont suivis."""
import calendar, json, os, sqlite3, sys, time, urllib.request, urllib.error
ICI = os.path.dirname(os.path.abspath(__file__)); DB = os.path.join(ICI, "donnees", "tokens.db")
GT = "https://api.geckoterminal.com/api/v2/networks/solana"; JUP = "https://lite-api.jup.ag/tokens/v2/search?query="
H = {"User-Agent": "labo", "Accept": "application/json"}
SLOTS = [5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240, 360, 720, 1440]
class Limiteur:
    def __init__(s, par_min): s.p = 60.0 / par_min; s.t = 0.0
    def attendre(s):
        d = s.t + s.p - time.time()
        if d > 0: time.sleep(d)
        s.t = time.time()
L = Limiteur(22); LJ = Limiteur(40)
def get(u, lim=L):
    for i in range(4):
        lim.attendre()
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30))
        except urllib.error.HTTPError as e:
            time.sleep(20 if e.code == 429 else 3 + 3 * i)
        except Exception: time.sleep(3 + 3 * i)
    return None
def init_db():
    c = sqlite3.connect(DB); c.executescript("""
    CREATE TABLE IF NOT EXISTS pools(pool TEXT PRIMARY KEY, token TEXT, nom TEXT, cree REAL, vu REAL);
    CREATE TABLE IF NOT EXISTS snaps(pool TEXT, slot INT, ts REAL, age REAL, prix REAL, liq REAL, fdv REAL,
      buys5 INT, sells5 INT, buyers5 INT, sellers5 INT, utr5 INT, vol5 REAL, pc5 REAL,
      buys1h INT, sells1h INT, buyers1h INT, sellers1h INT, utr1h INT, vol1h REAL, pc1h REAL, PRIMARY KEY(pool, slot));
    CREATE TABLE IF NOT EXISTS jup(token TEXT PRIMARY KEY, ts REAL, j TEXT);
    CREATE INDEX IF NOT EXISTS i_cree ON pools(cree);""")
    c.commit(); return c
def f(x):
    try: return float(x)
    except Exception: return None
def ligne(a, slot, now, cree):
    t = a.get("transactions") or {}; m5 = t.get("m5") or {}; h1 = t.get("h1") or {}; v = a.get("volume_usd") or {}; pc = a.get("price_change_percentage") or {}
    return (slot, now, (now - cree) / 60, f(a.get("base_token_price_usd")), f(a.get("reserve_in_usd")), f(a.get("fdv_usd")),
            m5.get("buys"), m5.get("sells"), m5.get("buyers"), m5.get("sellers"), m5.get("unique_traders"), f(v.get("m5")), f(pc.get("m5")),
            h1.get("buys"), h1.get("sells"), h1.get("buyers"), h1.get("sellers"), h1.get("unique_traders"), f(v.get("h1")), f(pc.get("h1")))
def cree_ts(s): return calendar.timegm(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S"))
def lister(c, pages=5):
    n = 0; derniere_nouvelle = 0
    for p in range(1, pages + 1):
        d = get(f"{GT}/new_pools?page={p}")
        if not d: continue
        now = time.time(); nouv_page = 0
        for x in d["data"]:
            a = x["attributes"]; pool = a["address"]; tok = (x["relationships"]["base_token"]["data"]["id"] or "").replace("solana_", "")
            if c.execute("SELECT 1 FROM pools WHERE pool=?", (pool,)).fetchone(): continue
            cr = cree_ts(a["pool_created_at"]); c.execute("INSERT INTO pools VALUES(?,?,?,?,?)", (pool, tok, a["name"], cr, now)); n += 1; nouv_page += 1
            c.execute("INSERT OR IGNORE INTO snaps VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (pool,) + ligne(a, 0, now, cr))
        derniere_nouvelle = nouv_page
    if derniere_nouvelle >= 18: print(time.strftime("%H:%M:%S"), "ATTENTION: dernière page presque entièrement nouvelle -> des pools ont pu être manqués", flush=True)
    c.commit(); return n
def echeances(c, now, maxn=30):
    """pools dont un créneau est dû : fenêtre [cible, cible*1.5+3 min]. Créneaux ratés = ignorés (jamais remplacés par une autre mesure)."""
    out = []
    for slot in SLOTS:
        lo = now - (slot * 1.5 + 3) * 60; hi = now - slot * 60
        for (pool, cree) in c.execute("SELECT pool, cree FROM pools WHERE cree BETWEEN ? AND ? AND pool NOT IN (SELECT pool FROM snaps WHERE slot=?) LIMIT ?", (lo, hi, slot, maxn)):
            out.append((slot, pool, cree, hi - cree))
    out.sort(key=lambda z: -z[3]); return out[:maxn]   # les plus en retard d'abord (ils vont expirer)
def snapshots(c):
    now = time.time(); due = echeances(c, now)
    if not due: return 0
    d = get(f"{GT}/pools/multi/" + ",".join(p for _, p, _, _ in due)); now = time.time()
    if not d: return 0
    par = {x["attributes"]["address"]: x["attributes"] for x in d["data"]}; n = 0
    for slot, pool, cree, _ in due:
        a = par.get(pool)
        if a is None: c.execute("INSERT OR IGNORE INTO snaps(pool,slot,ts,age) VALUES(?,?,?,?)", (pool, slot, now, (now - cree) / 60))   # pool introuvable = disparu
        else: c.execute("INSERT OR IGNORE INTO snaps VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (pool,) + ligne(a, slot, now, cree))
        n += 1
    c.commit(); return n
def audit(c):
    now = time.time(); r = c.execute("SELECT DISTINCT token FROM pools WHERE cree BETWEEN ? AND ? AND token NOT IN (SELECT token FROM jup) LIMIT 50", (now - 20 * 60, now - 8 * 60)).fetchall()
    toks = [x[0] for x in r if x[0]]
    if not toks: return 0
    d = get(JUP + ",".join(toks), LJ); now = time.time(); vus = set()
    if d is None: return 0          # panne réseau : on n'écrit RIEN (jamais « inconnu » par erreur)
    for t in (d or []):
        c.execute("INSERT OR REPLACE INTO jup VALUES(?,?,?)", (t["id"], now, json.dumps({k: t.get(k) for k in ("audit", "holderCount", "organicScore", "organicScoreLabel", "launchpad", "mcap", "fdv", "liquidity", "stats5m", "stats1h", "dev", "twitter", "website", "isVerified")}))); vus.add(t["id"])
    for t in toks:
        if t not in vus: c.execute("INSERT OR REPLACE INTO jup VALUES(?,?,?)", (t, now, "null"))   # inconnu de Jupiter = information aussi
    c.commit(); return len(toks)
def main():
    c = init_db(); dernier = 0; t0 = time.time()
    while True:
        if time.time() - dernier > 100: nl = lister(c); dernier = time.time(); print(time.strftime("%H:%M:%S"), "nouveaux pools", nl, "total", c.execute("SELECT COUNT(*) FROM pools").fetchone()[0], flush=True)
        ns = snapshots(c); na = audit(c)
        if ns == 0 and na == 0: time.sleep(10)
if __name__ == "__main__": main()
