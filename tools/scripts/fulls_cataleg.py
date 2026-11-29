"""R3 · Fulls de contacte per catalogar els recursos (tot menys l'entrevista).

Ús:
  source tools/env.sh
  "$VEA_PY" -I tools/scripts/fulls_cataleg.py --cap projectes/<cap> [--max 24]

Llegeix  <cap>/01_inventari/inventari.json
Escriu   <cap>/03_recursos/fulls/<clip>.jpg   (fins a 24 fotogrames per clip, amb el temps dins el clip)
         <cap>/03_recursos/cataleg_recursos.tsv   esquelet amb una fila per clip, per omplir amb visió
Els fulls es fan amb 1 fotograma cada max(2 s, durada/24) i es retolen amb el segon del clip, perquè el catàleg
pugui donar punts d'entrada i sortida.
"""
import argparse, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent)); import rutes  # noqa: E402
ROOT = rutes.PLUGIN
FONT = rutes.FONTS / "Acumin Pro/AcuminPro-Regular.otf"
COLS = ["clip", "carpeta", "durada_s", "camera", "fps", "in_s", "out_s", "escala", "accio", "lloc", "moment",
        "moviment_camera", "qualitat", "temes", "frase_ideal", "notes"]


def full(r, outdir, maxn):
    dst = outdir / "fulls" / (Path(r["clip"]).stem + ".jpg")
    if dst.exists(): return
    step = max(2.0, r["durada"] / maxn)
    n = min(maxn, max(1, int(r["durada"] // step)))
    cols = 6; rows = (n + cols - 1) // cols
    vf = (f"fps=1/{step:.3f},scale=320:-2,"
          f"drawtext=fontfile='{FONT}':text='%{{eif\\:t\\:d}} s':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.7,"
          f"tile={cols}x{rows}:padding=4:color=black,"
          f"pad=iw:ih+36:0:36:black,drawtext=fontfile='{FONT}':text='{r['clip']} · {r['carpeta']} · {r['durada']:.0f} s · 1 fotograma cada {step:.1f} s':x=8:y=8:fontsize=22:fontcolor=white")
    # -skip_frame nokey: només es descodifiquen fotogrames clau (molt més ràpid en 4K 10 bits; n'hi ha prou per mostrejar cada ≥2 s)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-skip_frame", "nokey", "-i", r["fitxer"], "-vf", vf,
                    "-frames:v", "1", "-an", str(dst)])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", required=True); ap.add_argument("--max", type=int, default=24)
    a = ap.parse_args()
    cap = Path(a.cap); out = cap / "03_recursos"; (out / "fulls").mkdir(parents=True, exist_ok=True)
    rows = [r for r in json.load(open(cap / "01_inventari/inventari.json")) if r["tipus"] == "video" and not r.get("rol")]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda r: full(r, out, a.max), rows))
    tsv = out / "cataleg_recursos.tsv"
    if not tsv.exists():
        with open(tsv, "w") as f:
            f.write("\t".join(COLS) + "\n")
            for r in rows:
                f.write("\t".join([r["clip"], r["carpeta"], str(r["durada"]), r["camera"], str(r["fps"])] + [""] * (len(COLS) - 5)) + "\n")
    print(f"{len(rows)} clips de recursos → {out}")


if __name__ == "__main__":
    main()
