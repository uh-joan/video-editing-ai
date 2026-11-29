"""Validació de R4: compara un guió generat (seleccio.tsv) amb el muntatge real d'un capítol de referència.

Ús: "$VEA_PY" -I tools/scripts/valida_guio.py <seleccio.tsv generada> <seleccio_entrevista.tsv real> <referencia_resolve_v3.tsv>
- seleccio_entrevista.tsv (de R10/anàlisi): trams de l'entrevista usats al final (entrevista_inici/fi, hh:mm:ss)
- referencia_resolve_v3.tsv: lectura de V1–V3 del projecte original (clip, src_in_s, src_out_s)
"""
import csv, sys


def secs(x):
    p = [float(v) for v in x.split(":")]
    while len(p) < 3: p.insert(0, 0)
    return p[0] * 3600 + p[1] * 60 + p[2]


def merge(iv):
    iv = sorted(iv); out = []
    for a, b in iv:
        if out and a <= out[-1][1]: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out


def length(iv): return sum(b - a for a, b in iv)


def inter(x, y):
    i = j = 0; t = 0
    while i < len(x) and j < len(y):
        a, b = max(x[i][0], y[j][0]), min(x[i][1], y[j][1])
        if b > a: t += b - a
        if x[i][1] < y[j][1]: i += 1
        else: j += 1
    return t


gen = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
real = list(csv.DictReader(open(sys.argv[2]), delimiter="\t"))
ref = list(csv.DictReader(open(sys.argv[3]), delimiter="\t"))

gv = merge([(float(e["src_in"]), float(e["src_out"])) for e in gen if e["tipus"] == "veu"])
rv = merge([(secs(r["entrevista_inici"]) - 0.5, secs(r["entrevista_fi"]) + 0.5) for r in real])
ov = inter(gv, rv)
total = max(float(e["rec_out"]) for e in gen)
ref_total = max(float(r["tl_out_s"]) for r in ref)
print("# Validació del guió (prova a cegues)\n")
print("## Veu\n")
print(f"| | Generat | Real |\n|---|---|---|\n| Veu total | {length(gv) / 60:.2f} min | {length(rv) / 60:.2f} min |\n| Durada del capítol | {total / 60:.2f} min | {ref_total / 60:.2f} min |")
print(f"\n- **Precisió:** {ov / length(gv):.0%} de la veu triada també la va fer servir l'editor")
print(f"- **Cobertura:** {ov / length(rv):.0%} de la veu de l'editor també és al guió generat (el guió generat té l'objectiu de 5–6 min de la bíblia)")

gfr = [e for e in gen if e["tipus"] == "veu"]
def in_real(a, b): return inter([[a, b]], rv) / (b - a)
print(f"- Primer fragment a l'entrevista {float(gfr[0]['src_in']) / 60:.2f} min (real: {secs(real[0]['entrevista_inici']) / 60:.2f}) · al real: {in_real(float(gfr[0]['src_in']), float(gfr[0]['src_out'])):.0%}")
print(f"- Últim fragment a l'entrevista {float(gfr[-1]['src_in']) / 60:.2f} min (real: {secs(real[-1]['entrevista_inici']) / 60:.2f}) · al real: {in_real(float(gfr[-1]['src_in']), float(gfr[-1]['src_out'])):.0%}")
back = sum(1 for p, q in zip(gfr, gfr[1:]) if float(q["src_in"]) < float(p["src_in"]) - 1)
print(f"- Fragments: {len(gfr)} (real: {len(real)}) · salts enrere: {back}")

# blocs de l'entrevista (per minuts) coberts
print("\n## Veu per trams de l'entrevista (5 min)\n\n| Tram | Generat (s) | Real (s) |\n|---|---|---|")
for k in range(0, int(max(rv[-1][1], gv[-1][1]) // 300 + 1) * 5, 5):
    w = [[k * 60, (k + 5) * 60]]
    print(f"| {k:02d}–{k + 5:02d} min | {inter(gv, w):.0f} | {inter(rv, w):.0f} |")

gi = [e for e in gen if e["pista"] == "V3"]
rr = [r for r in ref if r["pista"] == "V3"]
mateix_pla = sum(1 for e in gi if any(r["clip"] == e["clip"] and float(r["src_in_s"]) - 3 <= float(e["src_out"]) and float(e["src_in"]) <= float(r["src_out_s"]) + 3 for r in rr))
mateix_clip = sum(1 for e in gi if any(r["clip"] == e["clip"] for r in rr))
ins_t = sum(float(e["rec_out"]) - float(e["rec_in"]) for e in gi)
print(f"\n## Inserts\n\n- Inserts generats: {len(gi)} ({ins_t / total:.0%} de la pantalla) · reals: {len(rr)} ({sum(float(r["tl_out_s"]) - float(r["tl_in_s"]) for r in rr) / ref_total:.0%})")
print(f"- Del mateix clip que algun insert real: {mateix_clip} ({mateix_clip / len(gi):.0%})")
print(f"- **Del mateix moment del clip (±3 s) que un insert real: {mateix_pla} ({mateix_pla / len(gi):.0%})**")
