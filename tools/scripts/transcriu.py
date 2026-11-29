"""R2 · Transcripció d'una entrevista (o de qualsevol vídeo/àudio) amb Whisper local.

Ús:
  source tools/env.sh
  "$VEA_PY" -I tools/scripts/transcriu.py VIDEO --out projectes/<cap>/02_entrevista [--pista 1] [--prompt "vocabulari..."] [--nom entrevista]

--pista  pista d'àudio (1 = primera); per defecte la que recomana inventari (audio_pistes.tsv), si no, la 1
Sortides a --out:
  <nom>.wav            àudio 16 kHz mono extret
  <nom>.json           resultat complet de Whisper (segments i paraules amb temps)
  <nom>.txt            una línia per segment: [hh:mm:ss] text
  <nom>.srt            subtítols
  <nom>_paragrafs.md   text agrupat en paràgrafs per pauses (per llegir i fer l'índex temàtic)
"""
import argparse, json, os, subprocess, sys
from pathlib import Path

PROMPT_BASE = ("Entrevista en català de les Terres de l'Ebre, parlar de la Ràpita, sobre la vida marinera i les tradicions. "
               "Mon iaio, mon pare, ma mare, la Ràpita, la badia, pescadors, xarxa, barca, peix.")


def tc(s, ms=False):
    h, r = divmod(s, 3600); m, sec = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{sec:06.3f}".replace(".", ",") if ms else f"{int(h):02d}:{int(m):02d}:{int(sec):02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--out", required=True); ap.add_argument("--pista", type=int)
    ap.add_argument("--prompt", default=""); ap.add_argument("--nom", default="entrevista"); ap.add_argument("--idioma", default="ca")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    video = Path(a.video)

    pista = a.pista
    if pista is None:
        tsv = out.parent / "01_inventari" / "audio_pistes.tsv"
        if tsv.exists():
            for l in tsv.read_text().splitlines()[1:]:
                c = l.split("\t")
                if c[0] == video.name and c[-1] == "SÍ": pista = int(c[1])
        pista = pista or 1
    print(f"Pista d'àudio: {pista}", file=sys.stderr)

    wav = out / f"{a.nom}.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(video), "-map", f"0:a:{pista - 1}",
                    "-ac", "1", "-ar", "16000", str(wav)], check=True)

    import mlx_whisper
    r = mlx_whisper.transcribe(str(wav), path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language=a.idioma,
                               initial_prompt=(PROMPT_BASE + " " + a.prompt).strip(), word_timestamps=True,
                               condition_on_previous_text=False, verbose=False)
    r["_font"] = dict(video=str(video), pista=pista)
    json.dump(r, open(out / f"{a.nom}.json", "w"), ensure_ascii=False)

    segs = r["segments"]
    with open(out / f"{a.nom}.txt", "w") as f:
        for s in segs: f.write(f"[{tc(s['start'])}] {s['text'].strip()}\n")
    with open(out / f"{a.nom}.srt", "w") as f:
        for i, s in enumerate(segs, 1):
            f.write(f"{i}\n{tc(s['start'], True)} --> {tc(s['end'], True)}\n{s['text'].strip()}\n\n")
    # Paràgrafs: nou paràgraf quan hi ha una pausa de més de 2,5 s (sovint, canvi de pregunta)
    par, cur, ini, fi = [], [], None, 0
    for s in segs:
        if cur and s["start"] - fi > 2.5:
            par.append((ini, fi, " ".join(cur))); cur = []
        if not cur: ini = s["start"]
        cur.append(s["text"].strip()); fi = s["end"]
    if cur: par.append((ini, fi, " ".join(cur)))
    forats = [(p["end"], q["start"]) for p, q in zip(segs, segs[1:]) if q["start"] - p["end"] > 10]
    with open(out / f"{a.nom}_paragrafs.md", "w") as f:
        f.write(f"# Transcripció per paràgrafs · {video.name} (pista {pista})\n\n"
                f"Transcripció automàtica: els temps són fiables, el text s'ha de revisar.\n\n")
        if forats:
            f.write("**Forats sense text de més de 10 s** (silenci o un tram que Whisper no ha transcrit; escolta'ls): "
                    + ", ".join(f"{tc(x)}–{tc(y)}" for x, y in forats) + "\n\n")
        for i, (s, e, t) in enumerate(par, 1):
            f.write(f"**¶{i} · {tc(s)}–{tc(e)}** ({e - s:.0f} s)\n\n{t}\n\n")
    print(f"{len(segs)} segments, {len(par)} paràgrafs, {segs[-1]['end'] / 60:.1f} min", file=sys.stderr)


if __name__ == "__main__":
    main()
