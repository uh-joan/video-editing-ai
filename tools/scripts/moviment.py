#!/usr/bin/env python3
"""Mesura el moviment de càmera fotograma a fotograma (correlació de fase sobre una imatge reduïda).

Ús:
  moviment.py VIDEO [--ss S] [--t T] [--out fitxer.tsv]      → una fila per fotograma
  moviment.py --inventari --cap projectes/<cap> [--clips a,b]  → 01_inventari/moviment.json (entrevista + recursos)
  moviment.py --master --cap projectes/<cap> [--master-file ...]  → informe dels trams moguts del màster,
                                                                   amb el clip i el segon de font de cada tram

Columnes: t_s, dx, dy (píxels a 1920 d'amplada), vel (px/fotograma), tremolor (vel menys la mitjana mòbil
de 0,5 s: el moviment brusc que no és una panoràmica suau), dif (diferència mitjana de lluminositat).
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np

W, H = 384, 216          # mida d'anàlisi
ESCALA = 1920 / W        # per expressar el desplaçament en píxels d'1080p


def frames(video, ss=None, t=None, fps=25):
    cmd = ["ffmpeg", "-v", "error"]
    if ss is not None: cmd += ["-ss", str(ss)]
    if t is not None: cmd += ["-t", str(t)]
    cmd += ["-i", str(video), "-vf", f"fps={fps},scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32)
    p.wait()


TH, TW = H // 3, W // 3
FINESTRA = np.outer(np.hanning(TH), np.hanning(TW)).astype(np.float32)
# Les 8 zones de la vora d'una graella 3×3: si es mou la càmera, es mouen totes; si es mou la persona
# (que sol ocupar el centre), només algunes. La mediana dona el moviment de càmera.
ZONES = [(r, c) for r in range(3) for c in range(3) if (r, c) != (1, 1)]


def _sub(v0, v1, v2):
    d = v0 - 2 * v1 + v2
    return 0.5 * (v0 - v2) / d if abs(d) > 1e-9 else 0.0


def desplacament(a, b):
    """Desplaçament d'a respecte de b (amb precisió subpíxel) i alçada del pic de correlació (0–1)."""
    h, w = a.shape
    A = np.fft.fft2((a - a.mean()) * FINESTRA); B = np.fft.fft2((b - b.mean()) * FINESTRA)
    R = A * np.conj(B); R /= np.abs(R) + 1e-6
    c = np.fft.ifft2(R).real
    y, x = np.unravel_index(np.argmax(c), c.shape)
    fy = y + _sub(c[(y - 1) % h, x], c[y, x], c[(y + 1) % h, x])
    fx = x + _sub(c[y, (x - 1) % w], c[y, x], c[y, (x + 1) % w])
    if fy > h / 2: fy -= h
    if fx > w / 2: fx -= w
    return fx, fy, c[y, x]


def moviment_camera(f, prev):
    v = []
    for r, c in ZONES:
        sl = (slice(r * TH, (r + 1) * TH), slice(c * TW, (c + 1) * TW))
        v.append(desplacament(f[sl], prev[sl]))
    v = np.array(v)
    return float(np.median(v[:, 0])) * ESCALA, float(np.median(v[:, 1])) * ESCALA, float(np.median(v[:, 2]))


def tremolor(a, talls=(), fps=25):
    """vel menys la seva mitjana mòbil de 0,5 s, calculada dins de cada pla (sense creuar els talls)."""
    t = a[:, 0]; vel = a[:, 3]; out = np.zeros_like(vel)
    vores = [t[0] - 1] + sorted(talls) + [t[-1] + 1]
    k = max(1, int(fps * 0.5))
    for s, e in zip(vores[:-1], vores[1:]):
        m = (t > s + 0.06) & (t < e - 0.02)
        if m.sum() < 2: continue
        v = vel[m]; ker = np.ones(min(k, len(v))) / min(k, len(v))
        out[m] = np.abs(v - np.convolve(v, ker, mode="same"))
    return out


def mesura(video, ss=None, t=None, fps=25, talls=()):
    rows = []; prev = None; i = 0; t0 = ss or 0.0
    for f in frames(video, ss, t, fps):
        if prev is not None:
            dx, dy, pic = moviment_camera(f, prev)
            dif = float(np.abs(f - prev).mean())
            rows.append([t0 + i / fps, dx, dy, float(np.hypot(dx, dy)), pic, dif])
        prev = f; i += 1
    a = np.array(rows) if rows else np.zeros((0, 6))
    if len(a):
        for tc in talls:   # el fotograma del tall no és moviment de càmera
            a[np.abs(a[:, 0] - tc) <= 0.06, 3] = 0
        a = np.column_stack([a, tremolor(a, talls, fps)])
    return a  # t, dx, dy, vel, pic, dif, tremolor


# Llindars (px/fotograma a 1080p). Una entrevista és de trípode: qualsevol moviment és un cop o un reenquadrament
# (Pepita 2, 0:38: cops de 5–7 px sobre una base de 0,2). En un recurs, una panoràmica suau és vàlida:
# només compta el tremolor (canvis bruscos de velocitat) o un moviment molt ràpid.
LL_ENTREVISTA = 2.5
LL_RECURS_TREMOLOR = 6.0
LL_RECURS_VEL = 60.0
DESP_DERIVA = 80.0


def mascara(a, quieta):
    """quieta: array booleà (o bool) que diu si el pla hauria de ser fix (entrevista)."""
    quieta = np.broadcast_to(np.asarray(quieta, bool), a[:, 0].shape)
    borros = (a[:, 5] > 18) & (a[:, 4] < 0.08) & (a[:, 3] > 0)
    return np.where(quieta, (a[:, 3] > LL_ENTREVISTA) | borros,
                    (a[:, 6] > LL_RECURS_TREMOLOR) | (a[:, 3] > LL_RECURS_VEL) | borros)


def trams(a, quieta=False, min_dur=0.12, unir=0.4, talls=()):
    """Trams on la càmera es mou de manera no desitjada."""
    if not len(a): return []
    mou = mascara(a, quieta)
    for tc in talls:   # un tall de muntatge no és moviment de càmera
        mou &= ~(np.abs(a[:, 0] - tc) < 0.06)
    out = []; ini = None
    for t, m in zip(a[:, 0], mou):
        if m and ini is None: ini = t
        if not m and ini is not None: out.append([ini, t]); ini = None
    if ini is not None: out.append([ini, a[-1, 0]])
    fus = []
    for s, e in out:
        if fus and s - fus[-1][1] <= unir: fus[-1][1] = e
        else: fus.append([s, e])
    res = []
    for s, e in fus:
        if e - s < min_dur: continue
        sel = (a[:, 0] >= s) & (a[:, 0] <= e)
        desp = float(np.hypot(a[sel, 1].sum(), a[sel, 2].sum()))   # desplaçament net: la càmera va cap a un costat; un gest va i torna
        res.append(dict(ini=round(float(s), 2), fi=round(float(e), 2), desp=round(desp, 1), vel_max=round(float(a[sel, 3].max()), 1),
                        vel_mitjana=round(float(a[sel, 3].mean()), 1), dif_max=round(float(a[sel, 5].max()), 1)))
    return res


def mmss(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def informe_master(cap, master):
    g = json.load(open(cap / "04_guio/guio.json"))
    vis = [e for e in g["events"] if e.get("pista") in ("V1", "V2", "V3") and e.get("clip")]
    talls = sorted({round(e["rec_in"], 2) for e in vis} | {round(e["rec_out"], 2) for e in vis})
    a = mesura(master, talls=talls)

    def visible(t):  # l'esdeveniment de vídeo que es veu a t (la pista més alta)
        c = [e for e in vis if e["rec_in"] <= t < e["rec_out"]]
        return max(c, key=lambda e: e["pista"]) if c else None

    quieta = np.array([bool((v := visible(t)) and v["tipus"].startswith("entrevista")) for t in a[:, 0]])
    tr = trams(a, quieta=quieta, talls=talls)

    files = []
    for x in tr:
        e = visible((x["ini"] + x["fi"]) / 2)
        if e:
            sin = e.get("src_in", 0) + (x["ini"] - e["rec_in"])
            x.update(id=e.get("id"), tipus=e["tipus"], clip=e["clip"], src_ini=round(sin, 2), src_fi=round(sin + x["fi"] - x["ini"], 2))
        files.append(x)
    np.savetxt(cap / "08_render/moviment_master.tsv", a, fmt="%.3f", delimiter="\t",
               header="t_s\tdx\tdy\tvel\tpic\tdif\ttremolor", comments="")
    print(f"{'màster':>16} {'dur':>5} {'vel':>5} {'dif':>5}  id     tipus          clip            font")
    for x in files:
        print(f"{mmss(x['ini']):>7}–{mmss(x['fi']):<8} {x['fi']-x['ini']:5.2f} {x['vel_max']:5.1f} {x['dif_max']:5.1f}  "
              f"{x.get('id',''):6} {x.get('tipus',''):14} {x.get('clip',''):15} {x.get('src_ini','')}–{x.get('src_fi','')}")
    json.dump(files, open(cap / "08_render/moviment_master.json", "w"), indent=1, ensure_ascii=False)
    return files



def _mesura_clip(args):
    clip, fitxer, quieta, dest = args
    a = mesura(fitxer)
    np.savetxt(dest / f"{Path(clip).stem}.tsv", a, fmt="%.3f", delimiter="\t",
               header="t_s\tdx\tdy\tvel\tpic\tdif\ttremolor", comments="")
    tr = trams(a, quieta=quieta, min_dur=0.08)
    base = float(np.median(a[:, 3])) if len(a) else 0.0
    return clip, gradua(dict(quieta=quieta, base=round(base, 2), durada=round(float(a[-1, 0]) if len(a) else 0, 2), trams=tr))


def gradua(r):
    """Marca cada tram com a greu o no. En una càmera d'entrevista el llindar s'adapta al soroll de base:
    en un pla obert i quiet (base ~0) val 2,5 px (un cop al trípode, Pepita 2 0:38, en fa 5–7); en un primer pla
    la persona omple el quadre i el seu moviment se'n filtra (base ~1), així que el llindar puja a 10×base.
    Validat a Pepita 2: els reenquadraments reals de la càmera A passen de 15 px/fotograma; el moviment de la
    persona es queda en 3–8."""
    ll = max(LL_ENTREVISTA, 10 * r["base"]) if r["quieta"] else 0.0
    r["llindar"] = round(ll, 2)
    # també és greu una deriva lenta però sostinguda (l'operador reenquadra a poc a poc): desplaçament net ≥ 80 px
    # (Pepita 2, 2:40: 92 px en 0,9 s a 5 px/fotograma; un gest de la persona va i torna i queda per sota de ~30)
    for t in r["trams"]: t["greu"] = bool(t["vel_max"] >= ll or t.get("desp", 0) >= DESP_DERIVA) if r["quieta"] else True
    return r


def inventari(cap, nomes=None, proc=4):
    """Mesura les càmeres d'entrevista (pla quiet) i els recursos del catàleg. Escriu 01_inventari/moviment.json.
    Els trams de cada clip són en segons de font; el guió els evita."""
    import csv
    from concurrent.futures import ProcessPoolExecutor
    inv = {x["clip"]: x for x in json.load(open(cap / "01_inventari/inventari.json"))}
    entrev = [c for c, x in inv.items() if "entrevista" in (x.get("rol") or "")]
    rec = sorted({r["clip"] for r in csv.DictReader(open(cap / "03_recursos/cataleg_recursos.tsv"), delimiter="\t")})
    dest = cap / "01_inventari/moviment"; dest.mkdir(exist_ok=True)
    fj = cap / "01_inventari/moviment.json"
    res = json.load(open(fj)) if fj.exists() else {}
    feina = [(c, inv[c]["fitxer"], c in entrev, dest) for c in entrev + rec
             if c in inv and (nomes is None or c in nomes) and (nomes is not None or c not in res)]
    # primer els llargs (entrevista), perquè el temps total sigui mínim
    feina.sort(key=lambda f: -float(inv[f[0]].get("durada") or 0))
    with ProcessPoolExecutor(proc) as ex:
        for clip, r in ex.map(_mesura_clip, feina):
            res[clip] = r
            json.dump(res, open(fj, "w"), indent=1, ensure_ascii=False)
            mov = sum(t["fi"] - t["ini"] for t in r["trams"])
            print(f"{clip:14} {'entrevista' if r['quieta'] else 'recurs':10} {r['durada']:7.1f} s  {len(r['trams']):3} trams moguts ({mov:5.1f} s)", flush=True)
    return res

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?"); ap.add_argument("--ss", type=float); ap.add_argument("--t", type=float)
    ap.add_argument("--out"); ap.add_argument("--master", action="store_true"); ap.add_argument("--cap")
    ap.add_argument("--master-file"); ap.add_argument("--inventari", action="store_true"); ap.add_argument("--clips"); ap.add_argument("--quieta", action="store_true", help="pla de trípode (entrevista)")
    a = ap.parse_args()
    if a.inventari:
        inventari(Path(a.cap), set(a.clips.split(",")) if a.clips else None)
    elif a.master:
        cap = Path(a.cap)
        m = a.master_file or next((cap / "08_render").glob("*_master.mov"))
        informe_master(cap, Path(m))
    else:
        r = mesura(a.video, a.ss, a.t)
        if a.out:
            np.savetxt(a.out, r, fmt="%.3f", delimiter="\t", header="t_s\tdx\tdy\tvel\tpic\tdif\ttremolor", comments="")
        for x in trams(r, quieta=a.quieta): print(x)
