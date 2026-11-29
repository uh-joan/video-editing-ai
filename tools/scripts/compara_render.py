"""Validació de R5–R9: compara el render generat amb el render original al mateix fotograma de font.

Ús: "$VEA_PY" -I tools/scripts/compara_render.py --cap projectes/<cap> --render <generat.mov> --original <original.mov> --items <referencia_items.tsv>
Per a cada pla del guió generat (vídeo visible a dalt), busca el mateix instant de la mateixa font a l'original (si
també hi és visible) i mesura la diferència de color (ΔE mitjà, 192×108) i en fa un full de parelles.
"""
import argparse, csv, json, subprocess
from pathlib import Path
import numpy as np

W, H = 192, 108


def frame(path, t):
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1",
                          "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(float) / 255 if len(raw) == W * H * 3 else None


def lab(rgb):
    c = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089]); f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", required=True); ap.add_argument("--render", required=True)
    ap.add_argument("--original", required=True); ap.add_argument("--items", required=True); ap.add_argument("--n", type=int, default=24)
    a = ap.parse_args(); cap = Path(a.cap)
    ev = json.load(open(cap / "04_guio/guio.json"))["events"]
    v3 = [(e["rec_in"], e["rec_out"]) for e in ev if e["pista"] == "V3"]
    ref = [r for r in csv.DictReader(open(a.items), delimiter="\t") if r["pista"] in ("V1", "V2", "V3")]
    pri = {"V3": 3, "V2": 2, "V1": 1}
    def top_orig(t):
        c = [r for r in ref if float(r["tl_in_s"]) <= t < float(r["tl_out_s"])]
        return max(c, key=lambda r: pri[r["pista"]]) if c else None
    parelles = []
    for e in ev:
        if e["pista"] not in ("V1", "V2", "V3") or e["rec_out"] - e["rec_in"] < 1: continue
        t = (e["rec_in"] + e["rec_out"]) / 2
        if e["pista"] != "V3" and any(i <= t < o for i, o in v3): continue
        s = e["src_in"] + (t - e["rec_in"])
        for r in ref:
            if r["clip"] == e["clip"] and float(r["src_in_s"]) + 0.3 <= s <= float(r["src_out_s"]) - 0.3:
                to = float(r["tl_in_s"]) + (s - float(r["src_in_s"]))
                if top_orig(to) is r and abs(float(r["zoom"] or 1) - (float(e.get("zoom") or 0) or float(r["zoom"] or 1))) < 0.05 and float(r["pan"] or 0) == 0:
                    parelles.append((t, to, e["clip"], e["pista"])); break
    parelles = parelles[:: max(1, len(parelles) // a.n)][: a.n]
    des, tiles = [], []
    m = np.ones((H, W), bool); m[: int(H * .22), int(W * .88):] = False; m[int(H * .78):, : int(W * .5)] = False
    for t, to, clip, pista in parelles:
        x, y = frame(a.render, t), frame(a.original, to)
        if x is None or y is None: continue
        de = float(np.linalg.norm(lab(x) - lab(y), axis=-1)[m].mean()); des.append((clip, pista, round(t, 1), round(to, 1), round(de, 2)))
        tiles.append(np.concatenate([x, y], 1))
    if tiles:
        rows = [np.concatenate(tiles[i:i + 3], 1) for i in range(0, len(tiles) - len(tiles) % 3 or len(tiles), 3)]
        rows = [r for r in rows if r.shape[1] == rows[0].shape[1]]
        img = (np.concatenate(rows, 0) * 255).astype(np.uint8)
        p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{img.shape[1]}x{img.shape[0]}",
                            "-i", "-", "-vf", "scale=iw*2:ih*2", str(cap / "08_render/comparacio_color.png")], input=img.tobytes())
    mitj = np.mean([d[-1] for d in des]) if des else None
    L = ["# Comparació amb l'original (mateix fotograma de font)", "", f"Parelles: {len(des)} · **ΔE mitjà {mitj:.1f}** (≤3 imperceptible, 3–6 petit, >10 clar)", "",
         "| Clip | Pista | t generat | t original | ΔE |", "|---|---|---|---|---|"] + [f"| {c} | {p} | {t} | {to} | {d} |" for c, p, t, to, d in des] + \
        ["", "Full: `comparacio_color.png` (cada parella: generat | original)"]
    (cap / "08_render/comparacio.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
