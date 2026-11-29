"""R8 · Grafisme de Memòria salada: genera el títol i el rètol del capítol i prepara tots els gràfics com a
vídeos ProRes 4444 amb alfa (1920×1080, 25p), amb les foses ja incloses i la durada exacta del guió.

Ús:
  "$VEA_PY" -I tools/scripts/grafisme.py --calibra
      Ajusta mides i pesos de les fonts perquè "#Lo Rossegall" / "Miguel Ramon Rosales Cruelles" coincideixin amb els
      PNG originals de Rossegall, i desa estat/grafisme.json a la carpeta de treball (+ informe de semblança).
  "$VEA_PY" -I tools/scripts/grafisme.py --cap projectes/<cap> --titol "#Lo Rossegall" --nom "Miguel Ramon Rosales Cruelles" --alies "#Lo Pito"
      Llegeix 04_guio/guio.json (temps dels gràfics) i escriu 05_grafisme/*.png i *.mov.
"""
import hashlib, shutil
import argparse, json, os, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent)); import rutes  # noqa: E402
ROOT = rutes.PLUGIN
PL = rutes.PLANTILLES; FONTS = rutes.FONTS
CIAN = (0xB9, 0xE0, 0xE2, 255)
W4, H4 = 3840, 2160
ACUMIN = {k: str(FONTS / "Acumin Pro" / f"AcuminPro-{k}.otf") for k in ("Light", "Regular", "Medium", "SemiBold", "Bold", "Thin", "ExtraLight")}
TYPEW = (str(FONTS / "AmericanTypewriter.ttc"), 2)  # index 2 = Bold (es verifica a --calibra)
FIXOS = dict(mosca=PL / "rossegall_png/carmeMesa de trabajo 1 copia.png", credits=PL / "rossegall_png/creditsmemoria.png",
             degradat=PL / "cortines_originals/04_Gurugu-degradat.png", cartela=PL / "rossegall_png/lligallos22Mesa de trabajo 1.png")


def font(spec, size):
    if isinstance(spec, tuple): return ImageFont.truetype(spec[0], size, index=spec[1])
    return ImageFont.truetype(spec, size)


def ink_bbox(text, f):
    im = Image.new("L", (W4, 800)); d = ImageDraw.Draw(im); d.text((50, 200), text, font=f, fill=255)
    a = np.array(im) > 40; ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    return xs[0] - 50, ys[0] - 200, xs[-1] - 50, ys[-1] - 200  # relatiu a l'origen del text


def fit_size(text, spec, target_w, lo=20, hi=900):
    for _ in range(30):
        mid = (lo + hi) / 2; x0, _, x1, _ = ink_bbox(text, font(spec, int(round(mid))))
        if x1 - x0 + 1 < target_w: lo = mid
        else: hi = mid
    return int(round((lo + hi) / 2))


def draw_right(d, text, spec, size, right, top):
    f = font(spec, size); x0, y0, x1, y1 = ink_bbox(text, f)
    d.text((right - x1, top - y0), text, font=f, fill=CIAN)


def draw_left(d, text, spec, size, left, top):
    f = font(spec, size); x0, y0, x1, y1 = ink_bbox(text, f)
    d.text((left - x0, top - y0), text, font=f, fill=CIAN)


def render_titol(cfg, titol, sub="Memòria salada"):
    c = cfg["titol"]; im = Image.new("RGBA", (W4, H4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    size = c["mida1"]; f = font(ACUMIN[c["pes1"]], size)
    x0, _, x1, _ = ink_bbox(titol, f)
    if x1 - x0 > c["max_amplada1"]: size = int(size * c["max_amplada1"] / (x1 - x0))   # títols llargs: es redueix
    # mantenim la línia base: el "top" de tinta depèn de les lletres; fem servir l'alçada de la "L"
    fL = font(ACUMIN[c["pes1"]], size); _, yL, _, _ = ink_bbox("L", fL); _, yT, _, _ = ink_bbox(titol, fL)
    draw_right(d, titol, ACUMIN[c["pes1"]], size, c["dreta"], c["top_L"] + (yT - yL))
    d.rectangle([c["guio"][0], c["guio"][1], c["guio"][2], c["guio"][3]], fill=CIAN)
    draw_right(d, sub, TYPEW, c["mida2"], c["dreta"], c["top2"])
    return im


def render_nom(cfg, nom, alies):
    c = cfg["nom"]; im = Image.new("RGBA", (W4, H4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fM = font(ACUMIN[c["pes1"]], c["mida1"]); _, yM, _, _ = ink_bbox("M", fM); _, yN, _, _ = ink_bbox(nom, fM)
    draw_left(d, nom, ACUMIN[c["pes1"]], c["mida1"], c["esquerra1"], c["top_M"] + (yN - yM))
    f2 = font(ACUMIN[c["pes2"]], c["mida2"]); _, yH, _, _ = ink_bbox("#", f2); _, yA, _, _ = ink_bbox(alies, f2)
    draw_left(d, alies, ACUMIN[c["pes2"]], c["mida2"], c["esquerra2"], c["top_hash"] + (yA - yH))
    return im


def iou(a, b):
    A = np.array(a.getchannel("A")) > 60; B = np.array(b.getchannel("A")) > 60
    return float((A & B).sum() / max(1, (A | B).sum()))


def calibra():
    global TYPEW
    cfg = {}
    # Títol: "#Lo Rossegall" ocupa x 1276–3539, y 930–1288; guió 3429–3538 × 1387–1397; "Memòria salada" x 2404–3538, y 1437–1542
    best = None
    for pes in ("Thin", "ExtraLight", "Light", "Regular"):
        s = fit_size("#Lo Rossegall", ACUMIN[pes], 2264)
        _, y0, _, y1 = ink_bbox("#Lo Rossegall", font(ACUMIN[pes], s)); err = abs((y1 - y0 + 1) - 359)
        if best is None or err < best[0]: best = (err, pes, s)
    _, pes1, s1 = best
    _, yL, _, _ = ink_bbox("L", font(ACUMIN[pes1], s1)); _, yT, _, _ = ink_bbox("#Lo Rossegall", font(ACUMIN[pes1], s1))
    tw = None
    for idx in range(0, 6):
        try:
            spec = (TYPEW[0], idx); s2 = fit_size("Memòria salada", spec, 1135)
            _, y0, _, y1 = ink_bbox("Memòria salada", font(spec, s2)); err = abs((y1 - y0 + 1) - 106)
            fam = font(spec, 40).getname()
            if "Bold" in fam[1] and (tw is None or err < tw[0]): tw = (err, idx, s2, fam)
        except Exception: break
    TYPEW = (TYPEW[0], tw[1])
    cfg["typewriter_index"] = tw[1]
    cfg["titol"] = dict(pes1=pes1, mida1=s1, dreta=3539, top_L=930 - (yT - yL), guio=[3429, 1387, 3538, 1397], mida2=tw[2], top2=1437, max_amplada1=2700)
    # Nom: "Miguel Ramon Rosales Cruelles" x 212–1355 y 1767–1842; "#Lo Pito" x 205–379 y 1862–1897
    best = None
    for pes in ("Regular", "Medium", "SemiBold", "Bold"):
        s = fit_size("Miguel Ramon Rosales Cruelles", ACUMIN[pes], 1144)
        _, y0, _, y1 = ink_bbox("Miguel Ramon Rosales Cruelles", font(ACUMIN[pes], s))
        # el pes es tria per gruix de traç: compara la tinta total amb l'original
        im = Image.new("L", (W4, 400)); ImageDraw.Draw(im).text((0, 0), "Miguel Ramon Rosales Cruelles", font=font(ACUMIN[pes], s), fill=255)
        tinta = (np.array(im) > 60).sum()
        best = best or []; best.append((pes, s, tinta, y1 - y0 + 1))
    orig = np.array(Image.open(PL / "rossegall_png/Miguel.png").getchannel("A"))[1767:1843] > 60
    t_orig = orig.sum()
    pes, s, _, _ = min(best, key=lambda b: abs(b[2] - t_orig))
    _, yM, _, _ = ink_bbox("M", font(ACUMIN[pes], s)); _, yN, _, _ = ink_bbox("Miguel Ramon Rosales Cruelles", font(ACUMIN[pes], s))
    best2 = []
    for pes2 in ("Light", "Regular", "Medium"):
        s2 = fit_size("#Lo Pito", ACUMIN[pes2], 175)
        im = Image.new("L", (800, 200)); ImageDraw.Draw(im).text((0, 0), "#Lo Pito", font=font(ACUMIN[pes2], s2), fill=255)
        best2.append((pes2, s2, (np.array(im) > 60).sum()))
    o2 = (np.array(Image.open(PL / "rossegall_png/Miguel.png").getchannel("A"))[1855:1905, 190:400] > 60).sum()
    pes2, s2, _ = min(best2, key=lambda b: abs(b[2] - o2))
    _, yH, _, _ = ink_bbox("#", font(ACUMIN[pes2], s2)); _, yA, _, _ = ink_bbox("#Lo Pito", font(ACUMIN[pes2], s2))
    cfg["nom"] = dict(pes1=pes, mida1=s, esquerra1=212, top_M=1767 - (yN - yM), pes2=pes2, mida2=s2, esquerra2=205, top_hash=1862 - (yA - yH))
    rutes.estat("grafisme.json").write_text(json.dumps(cfg, indent=1, ensure_ascii=False, default=int))
    a = render_titol(cfg, "#Lo Rossegall"); b = render_nom(cfg, "Miguel Ramon Rosales Cruelles", "#Lo Pito")
    i1 = iou(a, Image.open(PL / "rossegall_png/lorossegall.png").crop((0, 0, W4, H4)))
    i2 = iou(b, Image.open(PL / "rossegall_png/Miguel.png"))
    out = rutes.ESTAT / "grafisme_calibracio"; out.mkdir(parents=True, exist_ok=True)
    for nm, im, ref in (("titol", a, "lorossegall.png"), ("nom", b, "Miguel.png")):
        r = Image.open(PL / "rossegall_png" / ref).crop((0, 0, W4, H4))
                # vermell = original, cian = generat
        A = np.array(r.getchannel("A")) > 60; B = np.array(im.getchannel("A")) > 60
        rgb = np.zeros((H4, W4, 3), np.uint8); rgb[A] = (230, 60, 60); rgb[B] = (80, 220, 230); rgb[A & B] = (255, 255, 255)
        Image.fromarray(rgb).resize((1920, 1080)).save(out / f"{nm}_comparacio.png")
    print(json.dumps(cfg, ensure_ascii=False, default=int)); print(f"Semblança (IoU de la tinta): títol {i1:.2f} · rètol {i2:.2f}")
    return cfg


def video(png_or_img, dur, out, fade_in=0, fade_out=0, opac=False):
    """PNG 4K → ProRes 4444 1080p25 amb alfa i foses (en fotogrames)."""
    tmp = out.with_suffix(".png")
    if isinstance(png_or_img, Image.Image): png_or_img.save(tmp); src = tmp
    else: src = Path(png_or_img)
    n = int(round(dur * 25)); fl = []
    if fade_in: fl.append(f"fade=t=in:st=0:d={fade_in / 25:.3f}:alpha={0 if opac else 1}")
    if fade_out: fl.append(f"fade=t=out:st={(n - fade_out) / 25:.3f}:d={fade_out / 25:.3f}:alpha={0 if opac else 1}")
    vf = ",".join(["scale=1920:1080:flags=lanczos", "format=yuva444p10le"] + fl)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "25", "-i", str(src), "-frames:v", str(n),
                    "-vf", vf, "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0", str(out)], check=True)


def capitol(cap, titol, nom, alies):
    cfg = json.loads(rutes.estat("grafisme.json").read_text())
    global TYPEW; TYPEW = (TYPEW[0], cfg["typewriter_index"])
    g = json.load(open(cap / "04_guio/guio.json"))
    ev = {e["tipus"]: e for e in g["events"] if e["tipus"].startswith("grafic")}
    out = cap / "05_grafisme"; out.mkdir(exist_ok=True)
    def fades(e):
        a, b = (e.get("fosa") or "0/0").split("/"); return int(a), int(b)
    plan = dict(titol=render_titol(cfg, titol), nom=render_nom(cfg, nom, alies), mosca=FIXOS["mosca"], credits=FIXOS["credits"],
                degradat=FIXOS["degradat"], cartela=FIXOS["cartela"])
    res = {}
    for k, src in plan.items():
        e = ev[f"grafic-{k}"]; dur = e["rec_out"] - e["rec_in"]; fi, fo = fades(e)
        if isinstance(src, Image.Image): src.save(out / f"{k}.png")
        video(src, dur, out / f"{k}.mov", fi, fo, opac=(k == "cartela"))
        # Resolve recorda els clips per ruta: si un gràfic canvia i es reescriu amb el mateix nom,
        # el render falla ("Failed to decode"). Per això cada versió es copia amb un nom segons el contingut.
        h = hashlib.sha1((out / f"{k}.mov").read_bytes()).hexdigest()[:8]
        vers = out / f"{k}_{h}.mov"
        if not vers.exists(): shutil.copy2(out / f"{k}.mov", vers)
        res[k] = dict(fitxer=str(vers), rec_in=e["rec_in"], rec_out=e["rec_out"], pista=e["pista"])
    json.dump(res, open(out / "grafisme.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--calibra", action="store_true"); ap.add_argument("--cap")
    ap.add_argument("--titol"); ap.add_argument("--nom"); ap.add_argument("--alies")
    a = ap.parse_args()
    if a.calibra: calibra()
    else: capitol(Path(a.cap), a.titol, a.nom, a.alies)
