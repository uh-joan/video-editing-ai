"""R5 + R6 (+ R7) · Construeix el projecte i el primer muntatge a DaVinci Resolve a partir de la selecció (R4).

Ús (Resolve Studio obert):
  source tools/env.sh
  PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" tools/scripts/munta_resolve.py --cap projectes/<cap> --projecte "<Nom>_AI"

Regles de seguretat: només crea o obre projectes que acaben en "_AI" o que es passen amb --nou-permes (p. ex. "Pepita 2").
Mai obre per escriure un projecte existent de la sèrie. Si el projecte ja existeix i és nostre, crea una timeline nova
("Muntatge vN") en lloc de tocar l'anterior.

Fa:
 R5  projecte 1080p25 YRGB Rec.709 · bins (Entrevista, Recursos, Grafisme, Audio) · importa el material
 R6  timeline amb pistes V1 càmera A · V2 càmera B · V3 inserts/dron · V4–V5 grafisme · A1 veu · A2 música;
     zoom base per tipus de càmera i punch-ins del guió
 R7  LUT apresa per grup de càmera al node 1 de cada clip (plantilles/luts, copiada a .../LUT/VEA/)
Escriu 07_resolve/muntatge.json amb el que s'ha creat.
"""
import argparse, csv, json, os, sys, time
from pathlib import Path

import DaVinciResolveScript as dvr

FPS = 25
ZOOM = {"lumix_entrevista_A": 1.105, "lumix_entrevista_B": 1.09, "lumix_recursos": 1.10, "dji_4k": 1.0, "dji_1080": 1.0, "altre": 1.0}
LUT = {"lumix_entrevista_A": "VEA/VEA_lumix_entrevista.cube", "lumix_entrevista_B": "VEA/VEA_lumix_entrevista.cube",
       "lumix_recursos": "VEA/VEA_lumix_recursos.cube", "dji_4k": "VEA/VEA_dji_4k.cube", "dji_1080": "VEA/VEA_dji_4k.cube"}


def grup(clip, camA, camB, inv):
    c = clip.upper()
    if clip == camA or clip in camA.split("|"): return "lumix_entrevista_A"
    if clip == camB or clip in camB.split("|"): return "lumix_entrevista_B"
    r = inv.get(clip, {})
    if r.get("corba") == "709": return "altre"      # ja és Rec.709: sense LUT de log
    if c.startswith("DJI_"): return "dji_1080" if (r.get("alcada") or 2160) <= 1080 else "dji_4k"
    if c.startswith("P1"): return "lumix_recursos"
    return "altre"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", required=True); ap.add_argument("--projecte", required=True)
    ap.add_argument("--nou-permes", action="store_true", help="permet un nom que no acaba en _AI (projecte nou, p. ex. 'Pepita 2')")
    ap.add_argument("--lut-entrevista", default="entrevista", choices=["entrevista", "recursos", "general"],
                    help="LUT de les càmeres d'entrevista: 'entrevista' (interior, com Rossegall) o 'recursos' (exterior)")
    a = ap.parse_args(); cap = Path(a.cap).resolve()
    r = dvr.scriptapp("Resolve"); assert r, "Resolve no respon (External scripting = Local?)"
    pm = r.GetProjectManager()
    existents = pm.GetProjectListInCurrentFolder() or []
    if not a.projecte.endswith("_AI") and not a.nou_permes: sys.exit("Per seguretat, el nom ha d'acabar en _AI (o --nou-permes)")
    if a.projecte in existents and not a.projecte.endswith("_AI"):
        # només permès si el vam crear nosaltres (marca a la carpeta del capítol)
        marca = cap / "07_resolve/creat_per_vea.txt"
        if not marca.exists() or marca.read_text().strip() != a.projecte: sys.exit(f"El projecte '{a.projecte}' ja existeix i no l'ha creat aquesta eina: no el toco")
    cur = pm.GetCurrentProject()
    if cur and cur.GetName() in ("_AI_proves",) or (cur and cur.GetName().endswith("_AI")): pm.SaveProject()
    nou = a.projecte not in existents
    p = pm.CreateProject(a.projecte) if nou else pm.LoadProject(a.projecte)
    assert p and p.GetName() == a.projecte
    (cap / "07_resolve").mkdir(exist_ok=True)
    if nou: (cap / "07_resolve/creat_per_vea.txt").write_text(a.projecte)

    # R5 · configuració (abans de cap timeline)
    for k, v in [("timelineFrameRate", "25"), ("timelinePlaybackFrameRate", "25"), ("timelineResolutionWidth", "1920"),
                 ("timelineResolutionHeight", "1080"), ("colorScienceMode", "davinciYRGB"), ("videoDataLevels", "Video")]:
        p.SetSetting(k, v)
    p.RefreshLUTList()

    LUT["lumix_entrevista_A"] = LUT["lumix_entrevista_B"] = f"VEA/VEA_lumix_{a.lut_entrevista}.cube"
    igu = {}
    if (cap / "01_inventari/igualacio.json").exists():
        igu = json.load(open(cap / "01_inventari/igualacio.json")).get("offset_A", {})
    g = json.load(open(cap / "04_guio/guio.json")); ev = g["events"]
    inv = {x["clip"]: x for x in json.load(open(cap / "01_inventari/inventari.json"))}
    gr = json.load(open(cap / "05_grafisme/grafisme.json"))
    for x in gr.values(): x["fitxer"] = str(Path(x["fitxer"]).resolve())
    mp = p.GetMediaPool(); root = mp.GetRootFolder()

    def bin_(name):
        for f in root.GetSubFolderList():
            if f.GetName() == name: return f
        return mp.AddSubFolder(root, name)

    def importa(folder, paths):
        mp.SetCurrentFolder(folder)
        have = {c.GetClipProperty("File Path"): c for c in folder.GetClipList()}
        falta = [x for x in paths if x not in have]
        for it in (mp.ImportMedia(falta) or []) if falta else []: have[it.GetClipProperty("File Path")] = it
        return have

    clips_video = sorted({e["clip"] for e in ev if e.get("clip") and e["pista"] in ("V1", "V2", "V3")})
    camA, camB = g["camA"], g["camB"]
    ent_paths = [inv[c]["fitxer"] for c in clips_video if c in (camA, camB) or c in camA.split("|") or c in camB.split("|")]
    rec_paths = [inv[c]["fitxer"] for c in clips_video if inv[c]["fitxer"] not in ent_paths]
    pool = {}
    pool.update(importa(bin_("Entrevista"), ent_paths)); pool.update(importa(bin_("Recursos"), rec_paths))
    pool.update(importa(bin_("Grafisme"), [x["fitxer"] for x in gr.values()]))
    pool.update(importa(bin_("Audio"), [str(cap / "06_audio/veu.wav"), str(cap / "06_audio/musica.wav")]))
    byname = {Path(k).name: v for k, v in pool.items()}

    # R6 · timeline
    n = 1 + sum(1 for i in range(1, p.GetTimelineCount() + 1) if p.GetTimelineByIndex(i).GetName().startswith("Muntatge"))
    tl = mp.CreateEmptyTimeline(f"Muntatge v{n}"); p.SetCurrentTimeline(tl)
    while tl.GetTrackCount("video") < 5: tl.AddTrack("video")
    while tl.GetTrackCount("audio") < 2: tl.AddTrack("audio", "stereo")
    st = tl.GetStartFrame()
    fr = lambda s: int(round(float(s) * FPS))
    infos, meta = [], []
    for e in sorted(ev, key=lambda e: e["rec_in"]):
        if e["pista"] in ("V1", "V2", "V3"):
            it = byname[e["clip"]]; sfps = float(it.GetClipProperty("FPS") or FPS)
            sf = int(round(float(e["src_in"]) * sfps)); dur = fr(e["rec_out"]) - fr(e["rec_in"])
            ef = sf + int(round(dur * sfps / FPS))
            infos.append({"mediaPoolItem": it, "startFrame": sf, "endFrame": ef, "trackIndex": int(e["pista"][1]), "recordFrame": st + fr(e["rec_in"]), "mediaType": 1})
            meta.append(e)
        elif e["tipus"] == "veu":
            it = byname["veu.wav"]
            infos.append({"mediaPoolItem": it, "startFrame": fr(e["src_in"]), "endFrame": fr(e["src_in"]) + fr(e["rec_out"]) - fr(e["rec_in"]), "trackIndex": 1, "recordFrame": st + fr(e["rec_in"]), "mediaType": 2})
            meta.append(e)
    for k, x in gr.items():
        it = byname[Path(x["fitxer"]).name]; d = fr(x["rec_out"]) - fr(x["rec_in"])
        infos.append({"mediaPoolItem": it, "startFrame": 0, "endFrame": d, "trackIndex": int(x["pista"][1]), "recordFrame": st + fr(x["rec_in"]), "mediaType": 1})
        meta.append(dict(tipus=f"grafic-{k}", pista=x["pista"]))
    mus = byname["musica.wav"]; T = fr(max(e["rec_out"] for e in ev))
    infos.append({"mediaPoolItem": mus, "startFrame": 0, "endFrame": T, "trackIndex": 2, "recordFrame": st, "mediaType": 2}); meta.append(dict(tipus="musica"))

    # AppendToTimeline per pista i en ordre (els solapaments a la mateixa pista es rebutgen en silenci)
    placed = []
    for info, m in zip(infos, meta):
        res = mp.AppendToTimeline([info])
        ok = bool(res and res[0])
        placed.append((m, res[0] if ok else None))
        if not ok: print("NO COL·LOCAT:", m.get("tipus"), m.get("id"), m.get("clip"), info["recordFrame"] - st, file=sys.stderr)

    # zoom i LUT
    lut_ok = lut_ko = 0
    for m, it in placed:
        if not it or m.get("pista") not in ("V1", "V2", "V3"): continue
        gk = grup(m["clip"], camA, camB, inv)
        z = float(m.get("zoom") or 0) or ZOOM.get(gk, 1.0)
        it.SetProperty("ZoomX", z); it.SetProperty("ZoomY", z)
        if gk in LUT:
            if it.SetLUT(1, LUT[gk]): lut_ok += 1
            else: lut_ko += 1
        if gk == "lumix_entrevista_A" and m["clip"] in igu:   # igualació de la càmera A amb la B (CDL, abans de la LUT)
            o = igu[m["clip"]]
            it.SetCDL({"NodeIndex": "1", "Slope": "1 1 1", "Offset": f"{o[0]} {o[1]} {o[2]}", "Power": "1 1 1", "Saturation": "1"})
    pm.SaveProject()
    resum = dict(projecte=a.projecte, timeline=tl.GetName(), col_locats=sum(1 for _, i in placed if i), fallits=[(m.get("tipus"), m.get("id")) for m, i in placed if not i],
                 lut_aplicades=lut_ok, lut_fallides=lut_ko, durada_frames=T)
    json.dump(resum, open(cap / "07_resolve/muntatge.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(resum, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
