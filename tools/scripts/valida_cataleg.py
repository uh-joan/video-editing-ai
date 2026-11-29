"""Validació de R3: els trams que l'editor va fer servir surten com a útils al catàleg?

Ús: "$VEA_PY" -I tools/scripts/valida_cataleg.py <cataleg.tsv> <referencia_resolve_v3.tsv>
La referència és la lectura (només lectura) de la pista V3 del projecte original: clip + src_in_s/src_out_s.
"""
import csv, sys

cat = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
ref = [r for r in csv.DictReader(open(sys.argv[2]), delimiter="\t") if r["pista"] == "V3"]
clips_cat = {r["clip"] for r in cat}

def f(x):
    try: return float(x)
    except Exception: return None

ok = parcial = fora = dolent = 0; detall = []
for u in ref:
    if u["clip"] not in clips_cat:
        continue  # clip d'una altra carpeta (arxiu): no és al catàleg d'aquest capítol
    a, b = float(u["src_in_s"]), float(u["src_out_s"])
    trams = [t for t in cat if t["clip"] == u["clip"] and f(t["in_s"]) is not None and f(t["out_s"]) is not None]
    best, bt = 0.0, None
    for t in trams:
        ov = max(0.0, min(b, f(t["out_s"]) + 1) - max(a, f(t["in_s"]) - 1)) / (b - a)  # tolerància d'1 s (fulls cada ≥2 s)
        if ov > best: best, bt = ov, t
    q = (bt or {}).get("qualitat", "")
    if best >= 0.99 and q != "dolent": ok += 1; st = "✔ dins un tram útil"
    elif best > 0 and q != "dolent": parcial += 1; st = f"~ parcial ({best:.0%})"
    elif best > 0: dolent += 1; st = "✘ dins un tram marcat dolent"
    else: fora += 1; st = "✘ fora de qualsevol tram"
    detall.append(f"| {u['clip']} | {a:.1f}–{b:.1f} s | {st} | {(bt or {}).get('escala', '')} · {(bt or {}).get('accio', '')[:60]} |")

n = ok + parcial + fora + dolent
print(f"# Validació del catàleg\n\nTrams usats per l'editor (clips d'aquest capítol): {n}\n")
print(f"- ✔ Coberts sencers per un tram útil: **{ok}** ({ok / n:.0%})\n- ~ Coberts en part: **{parcial}**\n- ✘ Dins un tram marcat dolent: **{dolent}**\n- ✘ Fora de cap tram: **{fora}**\n")
print("| Clip | Tram usat (font) | Resultat | Tram del catàleg |\n|---|---|---|---|")
print("\n".join(detall))
