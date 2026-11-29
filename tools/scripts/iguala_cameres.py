"""R7 (complement) · Igualació de les càmeres de l'entrevista: exposició i balanç de blancs de la càmera A respecte de la B.

Ús: "$VEA_PY" -I tools/scripts/iguala_cameres.py --cap projectes/<cap> [--n 16]
Agafa N instants sincronitzats (sincronia.tsv) i compara en log els percentils 30–70 % de cada canal de les dues
càmeres (fotograma sencer: totes dues veuen el mateix decorat). L'offset per canal (B - A) es desa a
01_inventari/igualacio.json i munta_resolve.py l'aplica com a CDL (Offset) als clips de la càmera A, abans de la LUT.
"""
import argparse, csv, json, subprocess
from pathlib import Path
import numpy as np

W, H = 160, 84


def frame(path, t):
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                          "-vf", f"scale={W}:{H}", "-pix_fmt", "rgb48le", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, "<u2").reshape(-1, 3).astype(float) / 65535 if len(raw) == W * H * 6 else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", required=True); ap.add_argument("--n", type=int, default=16)
    a = ap.parse_args(); inv = Path(a.cap) / "01_inventari"
    rows = {r["clip"]: r for r in json.load(open(inv / "inventari.json"))}
    seg = list(csv.DictReader(open(inv / "sincronia.tsv"), delimiter="\t"))
    ref = seg[0]["clip_ref"]; dref = rows[ref]["durada"]
    diffs, luma = [], []
    for t in np.linspace(dref * 0.08, dref * 0.95, a.n):
        s = next((x for x in seg if float(x["ref_ini_s"]) + 2 < t < float(x["ref_fi_s"]) - 2), None)
        if not s: continue
        fb, fa = frame(rows[ref]["fitxer"], t), frame(rows[s["clip_altre"]]["fitxer"], t + float(s["desfasament_s"]))
        if fb is None or fa is None: continue
        ya, yb = fa.mean(), fb.mean()
        if ya < 0.45 * yb: continue                     # càmera A tapada: no compta
        pa, pb = np.percentile(fa, [30, 50, 70], 0), np.percentile(fb, [30, 50, 70], 0)
        diffs.append((pb - pa).mean(0)); luma.append((ya, yb))
    off = np.median(np.array(diffs), 0) if diffs else np.zeros(3)
    res = {c: [round(float(v), 4) for v in off] for c in {x["clip_altre"] for x in seg}}
    json.dump(dict(offset_A=res, mostres=len(diffs), nota="CDL Offset (log) a aplicar a la càmera A"), open(inv / "igualacio.json", "w"), indent=1)
    print(f"{len(diffs)} mostres · offset A→B (R,G,B en log) = {', '.join(f'{v:+.3f}' for v in off)} · lluminositat mitjana A {np.mean([l[0] for l in luma]):.3f} vs B {np.mean([l[1] for l in luma]):.3f}")


if __name__ == "__main__":
    main()
