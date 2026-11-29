"""R1 (complement) · Sincronia entre les càmeres de l'entrevista, per correlació de l'envolupant d'àudio.

Ús: "$VEA_PY" -I tools/scripts/sincronia.py --cap projectes/<cap>
Llegeix 01_inventari/parelles_multicam.tsv (una càmera pot tenir diversos clips separats per "|") i audio_pistes.tsv.
La càmera de referència és la que té la pista de veu recomanada (ha de ser un sol clip).
Escriu 01_inventari/sincronia.tsv, una fila per clip de l'altra càmera:
  clip_ref · clip_altre · desfasament_s · confianca · ref_ini_s · ref_fi_s
  (t_clip_altre = t_ref + desfasament_s; vàlid per a temps de referència dins [ref_ini_s, ref_fi_s])
"""
import argparse, csv, json, subprocess
from datetime import datetime
from pathlib import Path
import numpy as np

SR = 8000; ENV = 100


def env(path, start, dur, pista=0):
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{max(0, start):.2f}", "-t", f"{dur:.2f}",
                          "-i", str(path), "-map", f"0:a:{pista}", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32); n = len(x) // (SR // ENV)
    e = np.log(np.sqrt((x[: n * (SR // ENV)].reshape(n, -1) ** 2).mean(1) + 1e-12)); e -= e.mean(); e /= e.std() + 1e-9
    return e


def ts(s):
    try: return datetime.fromisoformat(s).timestamp()
    except Exception: return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", required=True); ap.add_argument("--marge", type=float, default=300)
    a = ap.parse_args(); inv = Path(a.cap) / "01_inventari"
    rows = {r["clip"]: r for r in json.load(open(inv / "inventari.json"))}
    rec = [l.split("\t") for l in (inv / "audio_pistes.tsv").read_text().splitlines()[1:] if l.endswith("SÍ")]
    ref_clip = rec[0][0] if rec else None
    out = ["clip_ref\tclip_altre\tdesfasament_s\tconfianca\tref_ini_s\tref_fi_s"]
    for p in csv.DictReader(open(inv / "parelles_multicam.tsv"), delimiter="\t"):
        A, B = p["clip_a"].split("|"), p["clip_b"].split("|")
        if ref_clip in A: A, B = B, A
        ref = B[0] if len(B) == 1 else None
        if not ref: print("La càmera de referència té diversos clips: no suportat (fes servir la càmera d'un sol fitxer com a veu)"); continue
        R = rows[ref]; t_ref0 = ts(R["data"]); skew = None
        for clip in A:
            X = rows[clip]; d = X["durada"]
            # posició aproximada del clip dins la referència segons el rellotge (corregida pel desajust del primer clip)
            guess = (ts(X["data"]) - t_ref0) if ts(X["data"]) and t_ref0 else 0.0
            if skew is not None: guess -= skew
            mid_alt = min(max(d * 0.5, 60), d - 60)  # finestra al mig del clip de l'altra càmera
            w = min(90.0, d - 20)
            ea = env(X["fitxer"], mid_alt - w / 2, w)
            t_r = guess + mid_alt - w / 2 - (a.marge if skew is None else 20)
            span = w + 2 * (a.marge if skew is None else 20)
            er = env(R["fitxer"], t_r, span)
            c = np.correlate(er, ea, mode="valid") / len(ea)
            k = int(np.argmax(c)); t_ref_match = max(0, t_r) + k / ENV
            off = (mid_alt - w / 2) - t_ref_match        # t_alt = t_ref + off
            conf = float(c[k] / (abs(np.median(c)) + np.std(c) + 1e-9))
            if skew is None: skew = (ts(X["data"]) - t_ref0 if ts(X["data"]) and t_ref0 else 0.0) + off
            ri, rf = -off, -off + d
            out.append(f"{ref}\t{clip}\t{off:.3f}\t{conf:.1f}\t{ri:.2f}\t{rf:.2f}")
            print(f"{clip} = {ref} {off:+.3f} s · vàlid a la referència {ri:.1f}–{rf:.1f} s (confiança {conf:.1f})")
    (inv / "sincronia.tsv").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
