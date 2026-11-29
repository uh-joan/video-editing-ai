"""R10 · Llegeix (NOMÉS LECTURA) la timeline d'un projecte existent de Resolve: clip, fitxer, posició, tram de font,
zoom/pan/tilt i nombre de nodes de cada element de vídeo, i els clips d'àudio.

Ús: PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" tools/scripts/llegeix_resolve.py --projecte "<Nom>" --out <referencia_items.tsv> [--timeline "<nom>"]
No desa res: obre el projecte, llegeix, i torna al projecte que hi havia obert (sense desar-lo tampoc, si no és _AI).
"""
import argparse, sys
import DaVinciResolveScript as dvr

ap = argparse.ArgumentParser(); ap.add_argument("--projecte", required=True); ap.add_argument("--out", required=True); ap.add_argument("--timeline")
a = ap.parse_args()
r = dvr.scriptapp("Resolve"); pm = r.GetProjectManager()
prev = pm.GetCurrentProject(); prev_name = prev.GetName() if prev else None
if prev_name and prev_name.endswith("_AI"): pm.SaveProject()
p = prev if prev_name == a.projecte else pm.LoadProject(a.projecte)
assert p and p.GetName() == a.projecte, f"no puc obrir {a.projecte}"
tl = p.GetCurrentTimeline()
if a.timeline:
    tl = next(p.GetTimelineByIndex(i) for i in range(1, p.GetTimelineCount() + 1) if p.GetTimelineByIndex(i).GetName() == a.timeline)
fps = float(tl.GetSetting("timelineFrameRate") or 25); t0 = tl.GetStartFrame()
with open(a.out, "w") as f:
    f.write("pista\tclip\tfitxer\ttl_in_s\ttl_out_s\tsrc_in_s\tsrc_out_s\tzoom\tpan\ttilt\tnodes\n")
    for kind, pre in (("video", "V"), ("audio", "A")):
        for k in range(1, tl.GetTrackCount(kind) + 1):
            for it in tl.GetItemListInTrack(kind, k) or []:
                mp = it.GetMediaPoolItem()
                if not mp: continue
                try: sfps = float(mp.GetClipProperty("FPS"))
                except Exception: sfps = fps
                pr = it.GetProperty() if kind == "video" else {}
                nodes = it.GetNumNodes() if kind == "video" else ""
                f.write(f"{pre}{k}\t{mp.GetName()}\t{mp.GetClipProperty('File Path')}\t{(it.GetStart() - t0) / fps:.3f}\t{(it.GetEnd() - t0) / fps:.3f}\t"
                        f"{it.GetSourceStartFrame() / sfps:.3f}\t{it.GetSourceEndFrame() / sfps:.3f}\t{pr.get('ZoomX', '')}\t{pr.get('Pan', '')}\t{pr.get('Tilt', '')}\t{nodes}\n")
print(f"{a.projecte} / {tl.GetName()}: llegit → {a.out}", file=sys.stderr)
if prev_name and prev_name != a.projecte: pm.LoadProject(prev_name)
