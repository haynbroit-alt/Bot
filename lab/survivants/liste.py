"""Liste des paires USDT de l'archive publique Binance (data.binance.vision) et de celles qui ne sont PLUS cotées aujourd'hui (délistées) = les morts absents de mon entrepôt."""
import re, json, sys, urllib.request, urllib.parse
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "x"}), timeout=60).read().decode()
syms, marker = [], ""
while True:
    x = get(f"{S3}?delimiter=/&prefix=data/spot/monthly/klines/&max-keys=2000" + (f"&marker={urllib.parse.quote(marker)}" if marker else ""))
    syms += re.findall(r"<Prefix>data/spot/monthly/klines/([^/]+)/</Prefix>", x)
    if "<IsTruncated>true" not in x: break
    marker = re.search(r"<NextMarker>([^<]+)</NextMarker>", x).group(1)
usdt = sorted({s for s in syms if s.endswith("USDT")})
info = json.loads(get("https://data-api.binance.vision/api/v3/exchangeInfo")); vivants = {s["symbol"] for s in info["symbols"] if s["status"] == "TRADING"}
morts = [s for s in usdt if s not in vivants]
print(f"archive : {len(usdt)} paires USDT ; cotées aujourd'hui : {len([s for s in usdt if s in vivants])} ; DÉLISTÉES ou arrêtées : {len(morts)}")
json.dump(dict(usdt=usdt, morts=morts), open(sys.argv[1], "w"))
print(morts[:40])
