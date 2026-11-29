"""R7 · Aprèn el grade d'un capítol de referència i el converteix en LUTs .cube (una per grup de càmera).

Ús:
  "$VEA_PY" -I tools/scripts/aprendre_look.py --render <final.mov> --items <referencia_items.tsv> --out "$VEA_WORK/luts" [--n 40]

referencia_items.tsv: lectura (només lectura) del projecte original: pista, clip, fitxer, tl_in_s, tl_out_s, src_in_s,
src_out_s, zoom, pan, tilt. Per a cada grup de càmera agafa fotogrames on aquell clip és el que es veu a dalt, sense
reenquadrament (pan = tilt = 0), retalla la font amb el mateix zoom, i ajusta una funció polinòmica RGB→RGB
(grau 3) entre la font en log i el final graduat. Després l'avalua en una graella 33³ i escriu el .cube.
També la copia al directori mestre de LUTs de Resolve (subcarpeta VEA/), perquè SetLUT la trobi.
"""
import argparse, csv, json, os, shutil, subprocess
from pathlib import Path
import numpy as np

W, H = 192, 108
MASTER = "/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT"


def grup(clip):
    c = clip.upper()
    if c.startswith("DJI_05") or c.startswith("DJI_04"): return "dji_1080"
    if c.startswith("DJI_"): return "dji_4k"
    if c.startswith("P1"): return "lumix_vlog"
    return None


ENTREVISTA = set()  # clips d'entrevista (s'omple des de --entrevista); es graduen diferent dels recursos


def frame(path, t, crop=None):
    vf = (f"crop={crop[0]}:{crop[1]}:{crop[2]}:{crop[3]}," if crop else "") + f"scale={W}:{H}:flags=area"
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                          "-vf", vf, "-pix_fmt", "rgb48le", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) != W * H * 6: return None
    return np.frombuffer(raw, dtype="<u2").reshape(H, W, 3).astype(np.float64) / 65535.0


def probe_wh(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    w, h = o.strip().split(",")[:2]; return int(w), int(h)


def feats(x):
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    cols = [np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, r * b, g * b,
            r ** 3, g ** 3, b ** 3, r * r * g, r * r * b, g * g * r, g * g * b, b * b * r, b * b * g, r * g * b]
    return np.stack(cols, 1)


BASE_PANA = Path(MASTER) / "Panasonic/V-Log to V-709.cube"


def feats_simple(x):
    r, g, b = x[:, 0], x[:, 1], x[:, 2]
    return np.stack([np.ones_like(r), r, g, b, r * r, g * g, b * b, r ** 3, g ** 3, b ** 3], 1)


def load_cube(path):
    n, vals = None, []
    for l in open(path):
        l = l.strip()
        if l.startswith("LUT_3D_SIZE"): n = int(l.split()[1])
        elif l and (l[0].isdigit() or l[0] in "-."): vals.append([float(v) for v in l.split()[:3]])
    return np.array(vals).reshape(n, n, n, 3)  # [b][g][r]


def apply_cube(c, x):
    n = c.shape[0]; p = np.clip(x, 0, 1) * (n - 1); i0 = np.floor(p).astype(int).clip(0, n - 2); f = p - i0
    r0, g0, b0 = i0[:, 0], i0[:, 1], i0[:, 2]; fr, fg, fb = f[:, :1], f[:, 1:2], f[:, 2:3]
    out = 0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                w = (fr if dr else 1 - fr) * (fg if dg else 1 - fg) * (fb if db else 1 - fb)
                out = out + w * c[b0 + db, g0 + dg, r0 + dr]
    return out


def lab(rgb):
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--render", required=True); ap.add_argument("--items", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--entrevista", default="", help="clips de l'entrevista separats per comes (grup propi)")
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    ENTREVISTA.update(x.strip() for x in a.entrevista.split(",") if x.strip())
    items = [r for r in csv.DictReader(open(a.items), delimiter="\t") if r["pista"] in ("V1", "V2", "V3")]
    pri = {"V3": 3, "V2": 2, "V1": 1}

    def top(t):
        c = [r for r in items if float(r["tl_in_s"]) <= t < float(r["tl_out_s"])]
        return max(c, key=lambda r: pri[r["pista"]]) if c else None

    # mostres: punts on el clip visible no té reenquadrament
    mostres = {}
    for r in items:
        a0, b0 = float(r["tl_in_s"]), float(r["tl_out_s"])
        if b0 - a0 < 1.0 or float(r["pan"] or 0) != 0 or float(r["tilt"] or 0) != 0: continue
        t = (a0 + b0) / 2
        if t < 10.5 or 21.5 < t < 28 or top(t) is not r: continue   # evita el títol (1–10 s) i el rètol
        g = grup(r["clip"])
        if g == "lumix_vlog": g = "lumix_entrevista" if r["clip"] in ENTREVISTA else "lumix_recursos"
        if g: mostres.setdefault(g, []).append((t, r))
    resum, dades = {}, {}
    for g, ms in mostres.items():
        ms = ms[:: max(1, len(ms) // a.n)][: a.n]
        X, Y, idx = [], [], []
        for k, (t, r) in enumerate(ms):
            fpath = r["fitxer"]; sw, shh = probe_wh(fpath)
            z = float(r["zoom"] or 1); s = min(1920 / sw, 1080 / shh) * z
            cw, ch = int(round(1920 / s)), int(round(1080 / s)); cx, cy = (sw - cw) // 2, (shh - ch) // 2
            src_t = float(r["src_in_s"]) + (t - float(r["tl_in_s"]))
            fs = frame(fpath, src_t, (min(cw, sw), min(ch, shh), max(cx, 0), max(cy, 0))); ff = frame(a.render, t)
            if fs is None or ff is None: continue
            m = np.ones((H, W), bool); m[: int(H * .22), int(W * .9):] = False; m[int(H * .78):, : int(W * .5)] = False
            # descarta píxels amb molta textura (desalineació) amb un filtre suau
            def blur(x): return (x + np.roll(x, 1, 0) + np.roll(x, -1, 0) + np.roll(x, 1, 1) + np.roll(x, -1, 1)) / 5
            fs, ff = blur(fs), blur(ff)
            X.append(fs[m]); Y.append(ff[m]); idx.append(np.full(m.sum(), k))
        if not X: continue
        dades[g] = (np.concatenate(X), np.concatenate(Y), np.concatenate(idx))
    # grup general LUMIX (entrevista + recursos): és el que generalitza millor a escenes noves
    lx = [k for k in dades if k.startswith("lumix_")]
    if len(lx) > 1:
        dades["lumix_general"] = tuple(np.concatenate([dades[k][j] if j < 2 else dades[k][j] + 1000 * i for i, k in enumerate(lx)]) for j in range(3))
    for g, (X, Y, idx) in dades.items():
        test = idx % 4 == 3
        if test.sum() == 0 or (~test).sum() == 0: test = np.zeros(len(idx), bool); test[::7] = True  # pocs plans: píxels
        simple = g.startswith("lumix") and BASE_PANA.exists()
        if simple:
            # LUMIX: base = LUT oficial Panasonic V-Log→V-709, i a sobre un look senzill (corbes per canal + matriu):
            # pocs paràmetres → generalitza a llums i escenes que no són a la referència
            base = load_cube(BASE_PANA)
            Xb = apply_cube(base, X); F = feats_simple(Xb)
        else:
            lo, hi = np.percentile(X, 0.5, 0), np.percentile(X, 99.5, 0)
            F = feats(np.clip(X, lo, hi))
        A = F[~test]; lam = 1e-4 * np.eye(A.shape[1])
        coef = np.linalg.solve(A.T @ A + lam, A.T @ Y[~test])
        pred = np.clip(F @ coef, 0, 1)
        de = np.linalg.norm(lab(pred[test]) - lab(Y[test]), axis=1)
        de0 = np.linalg.norm(lab(np.clip(X[test], 0, 1)) - lab(Y[test]), axis=1)
        # graella 33³ (ordre .cube: R més ràpid)
        n = 33; v = np.linspace(0, 1, n)
        bb, gg, rr = np.meshgrid(v, v, v, indexing="ij")
        grid = np.stack([rr.ravel(), gg.ravel(), bb.ravel()], 1)
        lut = np.clip((feats_simple(apply_cube(base, grid)) if simple else feats(np.clip(grid, lo, hi))) @ coef, 0, 1)
        name = f"VEA_{g}.cube"
        with open(out / name, "w") as f:
            f.write(f'TITLE "VEA {g} (apres de referencia{", base Panasonic V-709" if simple else ""})"\nLUT_3D_SIZE {n}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
            for p in lut: f.write(f"{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
        try:
            os.makedirs(f"{MASTER}/VEA", exist_ok=True); shutil.copy(out / name, f"{MASTER}/VEA/{name}")
        except Exception as e: print("no s'ha pogut copiar al directori de Resolve:", e)
        resum[g] = dict(model="Panasonic V-709 + look simple" if simple else "polinomi grau 3", pixels=int(len(X)),
                        deltaE_test_mitjana=round(float(de.mean()), 2), deltaE_test_p90=round(float(np.percentile(de, 90)), 2),
                        deltaE_sense_lut=round(float(de0.mean()), 2), lut=name)
        print(g, resum[g])
    json.dump(resum, open(out / "aprenentatge.json", "w"), indent=1)


if __name__ == "__main__":
    main()
