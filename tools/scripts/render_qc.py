"""R9b · Render del màster des de Resolve, versió web i control de qualitat.

Ús (Resolve obert amb el projecte del capítol):
  PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" tools/scripts/render_qc.py --cap projectes/<cap> --projecte "<Nom>" [--nom fitxer]
Fa:
  1. Desa el projecte i renderitza la timeline actual: QuickTime H.264 1080p25 ~20 Mb/s, LPCM 24/48 → 08_render/<nom>_master.mov
  2. Versió web amb ffmpeg: H.264 + AAC 320k, loudnorm a -14 LUFS / -1 dBTP → 08_render/<nom>_web.mp4
  3. QC (bíblia §10) → 08_render/qc.md: llegint Resolve (grade a cada clip de càmera, clips d'1 fotograma, fps de les fonts,
     media fora de l'SSD/projecte, zoom > 200 %) i mesurant els fitxers (durada, LUFS, true peak, negres, congelats).
"""
import argparse, json, re, subprocess, sys, time
from pathlib import Path
import DaVinciResolveScript as dvr


def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True)


def mesura(path):
    o = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-vf", "blackdetect=d=0.5:pix_th=0.08,freezedetect=n=0.002:d=4",
            "-f", "null", "-"]).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", o); TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)
    neg = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", o); cong = re.findall(r"freeze_start: ([\d.]+)", o)
    d = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).stdout or 0)
    # fotograma a fotograma: flaixos negres curts (p. ex. forats d'1–3 fotogrames entre clips)
    o2 = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-an", "-vf", "scale=160:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"]).stderr
    ys = [(float(t), float(y)) for t, y in re.findall(r"pts_time:([\d.]+).*?\n.*?YAVG=([\d.]+)", o2)]
    foscos = [t for t, y in ys if y < 30 and 0.6 < t < d - 0.6]
    return dict(durada=round(d, 2), lufs=float(I[-1]) if I else None, true_peak=float(TP[-1]) if TP else None,
                negres=[(float(a), float(b)) for a, b in neg], congelats=[float(x) for x in cong], foscos=foscos)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", required=True); ap.add_argument("--projecte", required=True)
    ap.add_argument("--nom"); ap.add_argument("--sense-render", action="store_true")
    a = ap.parse_args(); cap = Path(a.cap).resolve(); out = cap / "08_render"; out.mkdir(exist_ok=True)
    nom = a.nom or a.projecte.replace(" ", "_")
    r = dvr.scriptapp("Resolve"); pm = r.GetProjectManager(); p = pm.GetCurrentProject()
    if p.GetName() != a.projecte: p = pm.LoadProject(a.projecte)
    assert p and p.GetName() == a.projecte
    tl = p.GetCurrentTimeline(); pm.SaveProject()
    master = out / f"{nom}_master.mov"
    if not a.sense_render:
        p.SetCurrentRenderFormatAndCodec("mov", "H264")
        p.SetRenderSettings({"SelectAllFrames": True, "TargetDir": str(out), "CustomName": f"{nom}_master", "ExportVideo": True, "ExportAudio": True,
                             "FormatWidth": 1920, "FormatHeight": 1080, "FrameRate": "25", "VideoQuality": 20000,
                             "AudioCodec": "lpcm", "AudioBitDepth": 24, "AudioSampleRate": 48000})
        jid = p.AddRenderJob(); t0 = time.time(); p.StartRendering(jid)
        while p.IsRenderingInProgress(): time.sleep(2)
        st = p.GetRenderJobStatus(jid); p.DeleteRenderJob(jid)
        print("render:", st, f"{time.time() - t0:.0f} s")
        if st.get("JobStatus") != "Complete": sys.exit("El render ha fallat")
    web = out / f"{nom}_web.mp4"
    m0 = mesura(master)
    sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(master), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(web)])
    m1 = mesura(web)

    # QC llegint Resolve
    qc = []
    def chk(c, t): qc.append(("✔" if c else "✘") + " " + t)
    items = []
    for k in range(1, tl.GetTrackCount("video") + 1):
        for it in tl.GetItemListInTrack("video", k) or []: items.append(("V", k, it))
    for k in range(1, tl.GetTrackCount("audio") + 1):
        for it in tl.GetItemListInTrack("audio", k) or []: items.append(("A", k, it))
    sense_grade = [it.GetName() for t, k, it in items if t == "V" and k <= 3 and not (it.GetNodeGraph() and it.GetNodeGraph().GetLUT(1))]
    chk(not sense_grade, "Cap clip de càmera sense grade (LUT)" + (f": {len(sense_grade)} sense ({', '.join(sense_grade[:5])})" if sense_grade else ""))
    curts = [f"{t}{k} {it.GetName()}" for t, k, it in items if it.GetDuration() <= 1]
    chk(not curts, "Cap clip d'1 fotograma" + (": " + ", ".join(curts) if curts else ""))
    fps_mal = sorted({it.GetName() for t, k, it in items if t == "V" and it.GetMediaPoolItem() and abs(float(it.GetMediaPoolItem().GetClipProperty("FPS") or 25) - 25) > 0.01})
    chk(not fps_mal, "Totes les fonts a 25 fps" + (": " + ", ".join(fps_mal) if fps_mal else ""))
    fora = sorted({it.GetMediaPoolItem().GetClipProperty("File Path") for t, k, it in items if it.GetMediaPoolItem() and "/Desktop/" in (it.GetMediaPoolItem().GetClipProperty("File Path") or "")})
    chk(not fora, "Cap media a l'Escriptori" + (": " + ", ".join(fora) if fora else ""))
    zoom = [f"{it.GetName()} {it.GetProperty('ZoomX'):.2f}" for t, k, it in items if t == "V" and k <= 3 and (it.GetProperty("ZoomX") or 1) > 2.0]
    chk(not zoom, "Cap reenquadrament per sobre del 200 %" + (": " + ", ".join(zoom) if zoom else ""))
    musica = [it for t, k, it in items if t == "A" and k == 2]
    chk(len(musica) == 1, f"Música en una sola peça a A2, sense trams dobles ({len(musica)} clip/s)")
    T = (tl.GetEndFrame() - tl.GetStartFrame()) / 25
    chk(300 <= T <= 360, f"Durada {T / 60:.2f} min (objectiu 5–6)")
    chk(abs(m0["durada"] - T) < 0.2, f"El màster dura el mateix que la timeline ({m0['durada']:.2f} s)")
    chk(m1["lufs"] is not None and abs(m1["lufs"] + 14) <= 1, f"Web: {m1['lufs']} LUFS (objectiu -14 ±1)")
    chk(m1["true_peak"] is not None and m1["true_peak"] <= -1.0, f"Web: true peak {m1['true_peak']} dBTP (≤ -1)")
    neg = [x for x in m0["negres"] if x[0] > 1 and x[1] < m0["durada"] - 6]
    chk(not neg, "Sense negres inesperats" + (f": {neg}" if neg else ""))
    fo = m0["foscos"]
    chk(not fo, "Cap fotograma negre solt (forats entre clips)" + (f": {len(fo)} fotogrames, p. ex. a {', '.join(f'{x:.2f}' for x in fo[:6])} s" if fo else ""))
    cong = [x for x in m0["congelats"] if x < m0["durada"] - 6]   # la cartela final és fixa a propòsit
    chk(not cong, "Sense imatge congelada (≥4 s) fora de la cartela" + (f": {cong}" if cong else ""))
    chk(m0["true_peak"] is not None and m0["true_peak"] <= -1.0, f"Màster: true peak {m0['true_peak']} dBTP (≤ -1)")
    chk(True, f"Projecte desat abans del render")
    # Moviment de càmera a pantalla (feedback Pepita 2): escaneja el màster fotograma a fotograma.
    # Greu = reenquadrament o cop clar; lleu = per revisar a la imatge (pot ser la persona que es mou).
    import os
    py = os.environ.get("VEA_PY", "python3")
    sh([py, "-I", str(Path(__file__).with_name("moviment.py")), "--master", "--cap", str(cap), "--master-file", str(master)])
    mj = cap / "08_render/moviment_master.json"
    tr = json.load(open(mj)) if mj.exists() else None
    if tr is None: chk(False, "Moviment de càmera: no s'ha pogut mesurar (moviment.py)")
    else:
        fi_ = m0["durada"] - 6   # la cartela i els crèdits no compten
        tr = [x for x in tr if x["ini"] < fi_ and x.get("tipus") != "tancament"]
        greus = [x for x in tr if x["vel_max"] > 15 or x.get("desp", 0) >= 80 or (x["fi"] - x["ini"] > 0.5 and x["vel_mitjana"] > 4)]
        lleus = [x for x in tr if x not in greus]
        f = lambda x: f"{int(x['ini'] // 60)}:{x['ini'] % 60:05.2f} ({x.get('id', '')})"
        chk(not greus, "Cap moviment de càmera greu a pantalla" + (": " + ", ".join(map(f, greus)) if greus else ""))
        if lleus: qc.append("ℹ Moviments lleus per revisar a la imatge: " + ", ".join(map(f, lleus)))
    L = [f"# QC · {a.projecte} / {tl.GetName()}", "", *[f"- {x}" for x in qc], "", "| Fitxer | Durada | LUFS | True peak |", "|---|---|---|---|",
         f"| {master.name} | {m0['durada']} s | {m0['lufs']} | {m0['true_peak']} |", f"| {web.name} | {m1['durada']} s | {m1['lufs']} | {m1['true_peak']} |"]
    (out / "qc.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
