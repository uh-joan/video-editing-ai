import json, re, sys, unicodedata
from difflib import SequenceMatcher

# Ús: alinea.py <final.json> <entrevista.json> <sortida.json>  (transcripcions de Whisper del final i de l'entrevista bruta)
fin = json.load(open(sys.argv[1]))
ent = json.load(open(sys.argv[2]))
OUT = sys.argv[3]

def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", w)

ew = [(norm(w["word"]), w["start"], w["end"]) for s in ent["segments"] for w in s.get("words", []) if norm(w["word"])]
etoks = [w[0] for w in ew]

def tc(s):
    m, sec = divmod(s, 60); h, m = divmod(int(m), 60)
    return f"{h:02d}:{int(m):02d}:{sec:05.2f}"

rows = []
for s in fin["segments"]:
    toks = [norm(w["word"]) for w in s.get("words", []) if norm(w["word"])]
    if len(toks) < 2:
        continue
    n = len(toks); best = (0, 0, n)
    q = " ".join(toks)
    for i in range(0, len(etoks) - 1):
        for L in (n - 1, n, n + 1):
            if L < 1 or i + L > len(etoks):
                continue
            r = SequenceMatcher(None, q, " ".join(etoks[i:i + L]), autojunk=False).ratio()
            if r > best[0]:
                best = (r, i, L)
    r, i, L = best
    rows.append(dict(f_ini=s["start"], f_fi=s["end"], text=s["text"].strip(), score=round(r, 2),
                     e_ini=ew[i][1], e_fi=ew[i + L - 1][2]))

json.dump(rows, open(OUT, "w"), ensure_ascii=False, indent=1)
for x in rows:
    print(f"{tc(x['f_ini'])}\t{tc(x['e_ini'])}-{tc(x['e_fi'])}\t{x['score']}\t{x['text']}")
