"""R1 · Inventari del material d'un capítol.

Ús:
  source tools/env.sh
  "$VEA_PY" -I tools/scripts/inventari.py --out projectes/<cap>/01_inventari CARPETA [CARPETA ...]
Opcions:
  --fps 25          cadència objectiu de la timeline (per a les alertes)
  --sense-tires     no generar les tires de fotogrames clau
  --sense-audio     no mesurar les pistes d'àudio (més ràpid)

Només llegeix el material. Sortides a --out:
  inventari.tsv / inventari.json   una fila per fitxer
  parelles_multicam.tsv            càmeres que han gravat alhora (entrevistes)
  audio_pistes.tsv                 mesura de cada pista d'àudio de les entrevistes
  alertes.md                       incompatibilitats amb el format
  resum.md                         resum per carpeta
  tires/<clip>.jpg                 8 fotogrames clau per clip
"""
import argparse, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

VIDEO = {".mov", ".mp4", ".mxf", ".m4v", ".avi", ".mts"}
IMATGE = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".psd"}
AUDIO = {".wav", ".aif", ".aiff", ".mp3", ".m4a", ".flac"}
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent)); import rutes  # noqa: E402
ROOT = rutes.PLUGIN
FONT = rutes.FONTS / "Acumin Pro/AcuminPro-Regular.otf"


def sh(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.stdout + p.stderr


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
                         capture_output=True, text=True).stdout
    return json.loads(out or "{}")


def frac(s):
    try:
        a, b = s.split("/"); return float(a) / float(b) if float(b) else 0.0
    except Exception:
        return 0.0


def camera(name, fmt_tags):
    n = name.upper()
    if n.startswith("DJI_"): return "DJI (dron)"
    if re.match(r"P\d{7}", n): return "Panasonic LUMIX"
    if n.startswith(("C00", "A00")): return "Sony"
    if n.startswith("GX") or n.startswith("GOPR"): return "GoPro"
    enc = (fmt_tags.get("encoder") or "").lower()
    if "resolve" in enc: return "Render DaVinci Resolve"
    return "desconeguda"


def luma_log(path, dur, bits):
    """Mesura la lluminositat d'uns quants fotogrames: el log té les llums altes baixes i els negres alçats."""
    vals = []
    for f in (0.2, 0.5, 0.8):
        o = sh(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{dur * f:.2f}", "-i", str(path), "-frames:v", "1",
                "-vf", "scale=320:-2,signalstats,metadata=print", "-an", "-f", "null", "-"])
        lo = re.search(r"YLOW=(\d+)", o); hi = re.search(r"YHIGH=(\d+)", o)
        if lo and hi:
            mx = (1 << bits) - 1
            vals.append((int(lo.group(1)) / mx, int(hi.group(1)) / mx))
    if not vals: return None, None, "?"
    lo = sum(v[0] for v in vals) / len(vals); hi = max(v[1] for v in vals)
    # 10 bits amb negres alçats: log encara que el cel arribi al 85 % (cas DJI_0873 de Cases Alcanar)
    tipus = "log" if (hi < 0.75 and lo > 0.05) or (bits >= 10 and lo > 0.08 and hi < 0.86) else "709"
    return round(lo, 3), round(hi, 3), tipus


def info(path, base):
    ext = path.suffix.lower()
    d = probe(path)
    fmt = d.get("format", {}); tags = fmt.get("tags", {})
    vs = [s for s in d.get("streams", []) if s.get("codec_type") == "video" and s.get("disposition", {}).get("attached_pic") != 1]
    aus = [s for s in d.get("streams", []) if s.get("codec_type") == "audio"]
    tc = next((s.get("tags", {}).get("timecode") for s in d.get("streams", []) if s.get("tags", {}).get("timecode")), "")
    tipus = "video" if ext in VIDEO and vs else "imatge" if ext in IMATGE else "audio" if ext in AUDIO or (aus and not vs) else "altre"
    r = dict(fitxer=str(path), clip=path.name, carpeta=str(path.parent.relative_to(base.parent)), tipus=tipus,
             camera=camera(path.name, tags) if tipus == "video" else "", durada=round(float(fmt.get("duration") or 0), 2),
             data=tags.get("creation_time", "")[:19], tc=tc, mida_mb=round(int(fmt.get("size") or 0) / 1e6, 1))
    if vs:
        v = vs[0]; pf = v.get("pix_fmt", "")
        bits = 10 if "10" in pf else 12 if "12" in pf else 8
        r.update(amplada=v.get("width"), alcada=v.get("height"), fps=round(frac(v.get("r_frame_rate", "0/1")), 3),
                 codec=v.get("codec_name"), perfil=v.get("profile", ""), pix_fmt=pf, bits=bits,
                 mbps=round(int(v.get("bit_rate") or fmt.get("bit_rate") or 0) / 1e6, 1))
        if tipus == "video":
            lo, hi, lg = luma_log(path, r["durada"], bits)
            r.update(luma_baix=lo, luma_alt=hi, corba=lg)
    r["audio"] = " + ".join(f"{a.get('channels')}ch {int(a.get('sample_rate', 0)) // 1000}k" for a in aus)
    r["n_pistes_audio"] = len(aus)
    return r


def tira(r, outdir):
    dst = outdir / "tires" / (Path(r["clip"]).stem + ".jpg")
    if dst.exists(): return
    n = 8; rate = n / max(r["durada"], 1)
    label = r["clip"].replace(":", "\\:")
    vf = (f"fps={rate:.5f},scale=240:-2,tile={n}x1,"
          f"drawtext=fontfile='{FONT}':text='{label}':x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.7")
    sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-skip_frame", "nokey", "-i", r["fitxer"],
        "-vf", vf, "-frames:v", "1", "-an", str(dst)])


def mesura_audio(r):
    """Mesura cada pista d'àudio en 120 s des del 20 % del clip. SNR = RMS - soroll de fons."""
    res = []
    st = r["durada"] * 0.2
    for i in range(r["n_pistes_audio"]):
        o = sh(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{st:.1f}", "-t", "120", "-i", r["fitxer"], "-map", f"0:a:{i}",
                "-af", "astats=measure_perchannel=none:measure_overall=RMS_level+Peak_level+Noise_floor", "-f", "null", "-"])
        g = lambda k: (re.findall(rf"{k}: (-?[\d.]+|-inf)", o) or ["-inf"])[-1]
        rms, pk, nf = (float(g(k)) if g(k) != "-inf" else None for k in ("RMS level dB", "Peak level dB", "Noise floor dB"))
        snr = round(rms - nf, 1) if rms is not None and nf is not None else None
        res.append(dict(clip=r["clip"], pista=i + 1, rms_db=rms, pic_db=pk, soroll_db=nf, snr_db=snr))
    return res


def ts(s):
    try: return datetime.fromisoformat(s).timestamp()
    except Exception: return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("carpetes", nargs="+"); ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=float, default=25); ap.add_argument("--sense-tires", action="store_true")
    ap.add_argument("--sense-audio", action="store_true")
    a = ap.parse_args()
    out = Path(a.out); (out / "tires").mkdir(parents=True, exist_ok=True)

    fitxers = []
    for c in a.carpetes:
        base = Path(c).resolve()
        for p in sorted(base.rglob("*")):
            if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in VIDEO | IMATGE | AUDIO:
                fitxers.append((p, base))
    print(f"{len(fitxers)} fitxers", file=sys.stderr)
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda t: info(*t), fitxers))
    videos = [r for r in rows if r["tipus"] == "video"]

    # Parelles multicàmera. Primer es construeixen les "preses" de cada càmera: clips llargs (>3 min) de la mateixa
    # carpeta que continuen just on acaba l'anterior (la càmera parteix el fitxer: ±30 s) formen una sola presa.
    # Després s'aparellen preses que se solapen en el temps (<15 min de diferència d'inici, el rellotge pot anar
    # desajustat) i duren gairebé el mateix (±5 %). Una presa = una càmera; els seus clips separats per "|".
    llargs = sorted([r for r in videos if r["durada"] > 180 and ts(r["data"])], key=lambda r: (r["carpeta"], ts(r["data"])))
    preses = []
    for r in llargs:
        t = ts(r["data"])
        q = next((q for q in preses if q["carpeta"] == r["carpeta"] and -5 <= t - q["fi"] <= 30), None)
        if q: q["clips"].append(r["clip"]); q["fi"] = t + r["durada"]; q["durada"] += r["durada"]
        else: preses.append(dict(carpeta=r["carpeta"], clips=[r["clip"]], ini=t, fi=t + r["durada"], durada=r["durada"]))
    parelles = []
    for i, x in enumerate(preses):
        for y in preses[i + 1:]:
            if set(x["clips"]) & set(y["clips"]): continue   # mateix nom de fitxer en dues carpetes: no és una parella
            if abs(x["ini"] - y["ini"]) < 900 and abs(x["durada"] - y["durada"]) <= max(2, 0.05 * max(x["durada"], y["durada"])):
                parelles.append(dict(clip_a="|".join(x["clips"]), clip_b="|".join(y["clips"]), durada=round(max(x["durada"], y["durada"]), 2),
                                     dif_inici_s=round(y["ini"] - x["ini"], 1)))
    for p in parelles:
        noms = set(p["clip_a"].split("|")) | set(p["clip_b"].split("|"))
        for r in videos:
            if r["clip"] in noms: r["rol"] = "entrevista (multicàmera)"

    # Mesura d'àudio de les entrevistes i tria de la millor pista
    pistes = []
    if not a.sense_audio:
        ent = [r for r in videos if r.get("rol")]
        with ThreadPoolExecutor(4) as ex:
            for res in ex.map(mesura_audio, ent): pistes += res
        if pistes:
            best = max((p for p in pistes if p["snr_db"] is not None), key=lambda p: p["snr_db"])
            best["recomanada"] = "SÍ"

    if not a.sense_tires:
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(lambda r: tira(r, out), videos))

    # Alertes respecte del format
    al = []
    for r in rows:
        if r["tipus"] == "video":
            if abs(r["fps"] - a.fps) > 0.01:
                al.append(f"- **{r['clip']}** ({r['carpeta']}): {r['fps']} fps en una timeline de {a.fps:g} fps → salts possibles; valorar Optical Flow o conformar")
            if r.get("alcada") and r["alcada"] < 1080:
                al.append(f"- **{r['clip']}**: resolució {r['amplada']}×{r['alcada']}, per sota de 1080p")
            elif r.get("alcada") == 1080 and r["camera"].startswith("DJI"):
                al.append(f"- **{r['clip']}**: dron a 1080p → no admet reenquadrament per sobre del 100 % sense perdre definició")
        if r["tipus"] == "imatge" and r.get("alcada") and r["alcada"] not in (1080, 2160):
            al.append(f"- **{r['clip']}**: imatge de {r['amplada']}×{r['alcada']} (s'esperava 1920×1080 o 3840×2160)")
        if str(r["fitxer"]).startswith(str(Path.home() / "Desktop")):
            al.append(f"- **{r['clip']}**: és a l'Escriptori → copiar-lo a l'SSD amb la resta del projecte")
    for p in pistes:
        if p.get("recomanada") and p["pic_db"] is not None and p["pic_db"] >= -0.1:
            al.append(f"- **{p['clip']} pista {p['pista']}** (veu recomanada): pics a {p['pic_db']} dBFS en la mostra → possible saturació; escoltar els moments forts")
    if not parelles:
        al.append("- No s'ha trobat cap parella multicàmera: comprova que les dues càmeres de l'entrevista hi siguin")

    cols = ["clip", "carpeta", "tipus", "rol", "camera", "durada", "data", "tc", "amplada", "alcada", "fps", "codec", "perfil",
            "pix_fmt", "bits", "corba", "luma_baix", "luma_alt", "mbps", "audio", "n_pistes_audio", "mida_mb", "fitxer"]
    with open(out / "inventari.tsv", "w") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows: f.write("\t".join(str(r.get(c, "")) for c in cols) + "\n")
    json.dump(rows, open(out / "inventari.json", "w"), ensure_ascii=False, indent=1)
    with open(out / "parelles_multicam.tsv", "w") as f:
        f.write("clip_a\tclip_b\tdurada\tdif_inici_s\n")
        for p in parelles: f.write(f"{p['clip_a']}\t{p['clip_b']}\t{p['durada']}\t{p['dif_inici_s']}\n")
    with open(out / "audio_pistes.tsv", "w") as f:
        f.write("clip\tpista\trms_db\tpic_db\tsoroll_db\tsnr_db\trecomanada\n")
        for p in pistes: f.write("\t".join(str(p.get(k, "")) for k in ("clip", "pista", "rms_db", "pic_db", "soroll_db", "snr_db", "recomanada")) + "\n")
    (out / "alertes.md").write_text("# Alertes de l'inventari\n\n" + ("\n".join(al) if al else "Cap alerta.") + "\n")

    # Resum per carpeta
    from collections import defaultdict
    g = defaultdict(list)
    for r in rows: g[r["carpeta"]].append(r)
    lin = ["# Resum de l'inventari", "", "| Carpeta | Vídeos | Durada | Formats | Corba | Altres |", "|---|---|---|---|---|---|"]
    for k, rs in g.items():
        vv = [r for r in rs if r["tipus"] == "video"]
        dur = sum(r["durada"] for r in vv)
        formats = sorted({f"{r['camera']} {r['amplada']}×{r['alcada']} {r['fps']:g}p" for r in vv})
        corbes = sorted({r.get("corba", "") for r in vv})
        altres = len(rs) - len(vv)
        lin.append(f"| {k} | {len(vv)} | {int(dur // 60)}:{int(dur % 60):02d} | {'<br>'.join(formats)} | {', '.join(corbes)} | {altres or ''} |")
    if parelles:
        lin += ["", "## Entrevista (parelles multicàmera)", ""]
        for p in parelles: lin.append(f"- {p['clip_a'].replace('|', ' + ')} ↔ {p['clip_b'].replace('|', ' + ')} · {p['durada'] / 60:.1f} min · inici separat {p['dif_inici_s']} s")
    rec = [p for p in pistes if p.get("recomanada")]
    if rec:
        p = rec[0]; lin.append(f"- **Pista de veu recomanada:** {p['clip']}, pista {p['pista']} (SNR {p['snr_db']} dB, soroll {p['soroll_db']} dB)")
    lin += ["", f"Alertes: {len(al)} (vegeu alertes.md)"]
    (out / "resum.md").write_text("\n".join(lin) + "\n")
    print("\n".join(lin))


if __name__ == "__main__":
    main()
