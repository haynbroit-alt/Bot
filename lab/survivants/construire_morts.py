"""Construit l'entrepôt SANS BIAIS DES SURVIVANTS : entrepôt actuel (150 plus échangées aujourd'hui) + toutes les paires USDT DÉLISTÉES de l'archive publique Binance (data.binance.vision, bougies 1 j mensuelles).
Exclus : jetons à levier (UP/DOWN/BULL/BEAR), stablecoins/fiat. Même format que donnees.py (F[8, actifs, jours], names, d0). Les horodatages 2025+ de l'archive sont en microsecondes -> convertis.
Usage : construire_morts.py liste.json entrepot.npz sortie.npz"""
import sys, json, io, zipfile, hashlib, urllib.request, urllib.error
import numpy as np
from concurrent.futures import ThreadPoolExecutor
S3 = "https://data.binance.vision/data/spot/monthly/klines/{s}/1d/{s}-1d-{y}-{m:02d}.zip"
EXC = {"USDC", "FDUSD", "TUSD", "BUSD", "USDP", "DAI", "EUR", "EURI", "AEUR", "USD1", "XUSD", "UST", "USDE", "PAXG", "XAUT", "WBTC", "WBETH", "BFUSD", "RLUSD", "AUD", "GBP", "BRL", "TRY", "RUB", "UAH", "NGN", "ZAR", "IDRT", "BKRW", "BIDR", "BVND", "USDS", "SUSD", "BCC", "VEN"}
L = json.load(open(sys.argv[1])); morts = [s for s in L["morts"] if s[:-4] not in EXC and not s[:-4].endswith(("UP", "DOWN", "BULL", "BEAR"))]
Z = np.load(sys.argv[2]); F0 = Z["F"]; names0 = [str(x) for x in Z["names"]]; d0 = int(Z["d0"]); T = F0.shape[2]
def mois(s):
    out = []
    for y in range(2017, 2027):
        for m in range(1, 13): out.append((s, y, m))
    return out
def prendre(t):
    s, y, m = t
    try: b = urllib.request.urlopen(urllib.request.Request(S3.format(s=s, y=y, m=m), headers={"User-Agent": "x"}), timeout=40).read()
    except urllib.error.HTTPError: return None
    except Exception: return "x"
    z = zipfile.ZipFile(io.BytesIO(b)); rows = []
    for ligne in z.read(z.namelist()[0]).decode().splitlines():
        k = ligne.split(","); ts = int(k[0]); ts = ts // 1000 if ts > 1e14 else ts; rows.append((ts, [float(k[1]), float(k[2]), float(k[3]), float(k[4]), float(k[5]), float(k[7]), float(k[8]), float(k[10])]))
    return rows
taches = [t for s in morts for t in mois(s)]; print(len(morts), "paires délistées ;", len(taches), "fichiers à tenter", file=sys.stderr)
res = {}
with ThreadPoolExecutor(32) as ex:
    for t, r in zip(taches, ex.map(prendre, taches)):
        if r and r != "x": res.setdefault(t[0], []).extend(r)
        elif r == "x": res.setdefault("_echecs", []).append(t)
echecs = res.pop("_echecs", []); res = {s: v for s, v in res.items() if len(v) > 120}
A = len(names0) + len(res); F = np.full((8, A, T), np.nan); F[:, :len(names0), :] = F0; names = names0 + list(res)
for i, s in enumerate(res):
    for ts, v in res[s]:
        j = ts // 86400000 - d0
        if 0 <= j < T: F[:, len(names0) + i, j] = v
np.savez_compressed(sys.argv[3], F=F, names=np.array(names), d0=d0)
print(f"paires délistées gardées : {len(res)} ; échecs réseau : {len(echecs)} ; total actifs {A} ; empreinte {hashlib.sha256(F.tobytes()).hexdigest()[:16]}")
