"""Collecte du LANGAGE HUMAIN : titres d'histoires Hacker News (API publique Algolia, sans clé) contenant des termes crypto, par tranches d'une semaine (<= 1000 résultats chacune).
Termes fixés d'avance : bitcoin, crypto, ethereum, blockchain, solana, defi. Sortie : JSON {objectID: [created_at_i, titre, points, commentaires]}. Aucune sélection sur le contenu."""
import json, sys, time, urllib.request, urllib.parse
TERMES = ["bitcoin", "crypto", "ethereum", "blockchain", "solana", "defi"]; H = {"User-Agent": "labo-recherche/1.0"}
def get(u):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30))
        except Exception: time.sleep(2 + 3 * i)
out = {}; t0 = 1502841600; fin = int(time.time()); semaine = 7 * 86400; k = 0
for t in range(t0, fin, semaine):
    for terme in TERMES:
        page = 0
        while True:
            q = urllib.parse.urlencode(dict(query=terme, tags="story", restrictSearchableAttributes="title", hitsPerPage=1000, page=page, numericFilters=f"created_at_i>={t},created_at_i<{t+semaine}"))
            d = get("https://hn.algolia.com/api/v1/search_by_date?" + q); time.sleep(0.12); k += 1
            if not d: break
            for h in d["hits"]: out[h["objectID"]] = [h["created_at_i"], h.get("title") or "", h.get("points") or 0, h.get("num_comments") or 0]
            if page + 1 >= d.get("nbPages", 1): break
            page += 1
    if k % 200 == 0: print(time.strftime("%H:%M:%S"), "semaine", t, "histoires", len(out), flush=True)
json.dump(out, open(sys.argv[1], "w")); print("FIN", len(out), flush=True)
