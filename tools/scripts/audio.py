"""R9a · Àudio del capítol: veu neta i música a mida.

Ús:
  "$VEA_PY" -I tools/scripts/audio.py veu   --cap projectes/<cap>
      Extreu la pista de veu recomanada sencera (48 kHz / 24 bits), amb filtre de greus, compressió suau i guany perquè
      els fragments del guió quedin a -18 LUFS. Com que és el fitxer sencer, els temps del guió hi valen tal qual.
  "$VEA_PY" -I tools/scripts/audio.py musica --cap projectes/<cap> [--pista "<fitxer.wav>"]
      Tria una pista instrumental de la llibreria (o la que s'indiqui), l'allarga amb fosa encreuada fins a la durada
      del capítol i hi aplica l'envolupant de la bíblia: sola a l'obert i al tancament, de llit (-22 dB) sota la veu,
      rampes d'1,5 s i fosa final de 32 fotogrames.
  "$VEA_PY" -I tools/scripts/audio.py instrumental [--llibreria DIR]
      Comprova amb Whisper quines pistes de la llibreria tenen veu cantada (paraules detectades) i desa el resultat.
"""
import argparse, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(os.environ.get("VEA_ROOT", Path(__file__).resolve().parents[2]))
# Llibreria de música de la sèrie: còpia dins el projecte (plantilles/musica); si no hi és, la carpeta original de la sèrie
LLIB = Path(__file__).resolve().parents[2] / "plantilles/musica"
if not LLIB.exists(): LLIB = Path.home() / "Desktop/Tot/Memòria Salada/06_Musica"
SR = 48000


def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True)


def lufs(path, ranges=None):
    """Sonoritat integrada; si hi ha trams, només d'aquests (concatenats)."""
    if ranges:
        sel = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in ranges)
        af = f"aselect='{sel}',asetpts=N/SR/TB,ebur128"
    else: af = "ebur128"
    o = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", af, "-f", "null", "-"]).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", o); return float(m[-1]) if m else None


def read(path):
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def write(x, path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-c:a", "pcm_s24le", str(path)], input=x.astype(np.float32).tobytes())
    assert p.returncode == 0


def veu(cap):
    g = json.load(open(cap / "04_guio/guio.json"))
    e0 = next(e for e in g["events"] if e["tipus"] == "veu")
    src = next(r["fitxer"] for r in json.load(open(cap / "01_inventari/inventari.json")) if r["clip"] == e0["clip"])
    pista = int(e0.get("audio_pista") or 1)
    out = cap / "06_audio"; out.mkdir(exist_ok=True); tmp = out / "veu_tmp.wav"
    sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-map", f"0:a:{pista - 1}", "-ac", "1", "-ar", str(SR),
        "-af", "highpass=f=80,acompressor=threshold=-22dB:ratio=3:attack=10:release=150:makeup=1", "-c:a", "pcm_s24le", str(tmp)])
    rng = [(e["src_in"], e["src_out"]) for e in g["events"] if e["tipus"] == "veu"]
    l = lufs(tmp, rng); gain = -18.0 - l
    sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp), "-af", f"volume={gain:.2f}dB,alimiter=limit=0.75:level=false",
        "-c:a", "pcm_s24le", str(out / "veu.wav")])
    tmp.unlink()
    print(f"veu.wav: {Path(src).name} pista {pista} · fragments a {l:.1f} LUFS → guany {gain:+.1f} dB → {lufs(out / 'veu.wav', rng):.1f} LUFS")


def instrumental(llib):
    import mlx_whisper
    res = {}
    for f in sorted(Path(llib).glob("*.wav")):
        r = mlx_whisper.transcribe(str(f), path_or_hf_repo="mlx-community/whisper-large-v3-turbo", no_speech_threshold=0.5,
                                   condition_on_previous_text=False, verbose=None)
        # Whisper "al·lucina" frases sobre música ("Thank you.", "I'm sorry."...): només comptem segments fiables
        ALUC = {"thank you", "thanks for watching", "i'm sorry", "thank you very much", "you", "bye", "music", "subtitles"}
        bons = [s for s in r["segments"] if s.get("avg_logprob", -9) > -0.45 and s.get("no_speech_prob", 1) < 0.25
                and re.sub(r"[^a-z' ]", "", s["text"].lower()).strip() not in ALUC and len(s["text"].split()) >= 3]
        n = sum(len(s["text"].split()) for s in bons)
        res[f.name] = dict(paraules_fiables=n, instrumental=n < 20, mostra=" / ".join(s["text"].strip() for s in bons[:3])[:120])
        print(f"{'✔' if n < 20 else '✘'} {f.name}: {n} paraules fiables {res[f.name]['mostra']}")
    (ROOT / "plantilles/musica_instrumental.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


def musica(cap, pista=None):
    g = json.load(open(cap / "04_guio/guio.json"))
    T = max(e["rec_out"] for e in g["events"])
    veus = sorted((e["rec_in"], e["rec_out"]) for e in g["events"] if e["tipus"] == "veu")
    if not pista:
        info = json.loads((ROOT / "plantilles/musica_instrumental.json").read_text())
        usades = json.loads((ROOT / "plantilles/musica_usada.json").read_text()) if (ROOT / "plantilles/musica_usada.json").exists() else {}
        cand = [k for k, v in info.items() if v["instrumental"] and k not in usades.values()]
        pista = str(LLIB / sorted(cand)[0])
    x = read(pista); xf = int(4 * SR)
    while len(x) < T * SR:                      # allarga amb fosa encreuada de 4 s (no se solapen dues passades senceres)
        y = read(pista); r = np.linspace(0, 1, xf)[:, None]
        x = np.concatenate([x[:-xf], x[-xf:] * (1 - r) + y[:xf] * r, y[xf:]])
    x = x[: int(T * SR)]
    # envolupant: 0 dB sola, -22 dB de llit sota la veu (trams de veu units si estan a menys de 3 s), rampes d'1,5 s
    m = []
    for a, b in veus:
        if m and a - m[-1][1] < 3: m[-1][1] = b
        else: m.append([a, b])
    t = np.arange(len(x)) / SR; env_db = np.zeros(len(x)); llit = -22.0; ramp = 1.5
    for a, b in m:
        env_db = np.minimum(env_db, np.interp(t, [a - ramp, a, b, b + ramp], [0, llit, llit, 0], left=0, right=0))
    gain = 10 ** (env_db / 20)
    nf = int(32 / 25 * SR); gain[-nf:] *= np.linspace(1, 0, nf)
    x = x * gain[:, None]
    out = cap / "06_audio"; out.mkdir(exist_ok=True); tmp = out / "musica_tmp.wav"; write(x, tmp)
    solo = [(0, veus[0][0])] if veus else [(0, T)]
    l = lufs(tmp, solo); g_db = -18.0 - l    # la música sola a l'obert al mateix nivell que la veu
    sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp), "-af", f"volume={g_db:.2f}dB,alimiter=limit=0.75:level=false", "-c:a", "pcm_s24le", str(out / "musica.wav")])
    tmp.unlink()
    usades = json.loads((ROOT / "plantilles/musica_usada.json").read_text()) if (ROOT / "plantilles/musica_usada.json").exists() else {}
    usades[cap.name] = Path(pista).name; (ROOT / "plantilles/musica_usada.json").write_text(json.dumps(usades, indent=1, ensure_ascii=False))
    print(f"musica.wav: {Path(pista).name} · {T:.1f} s · obert {l:.1f} → -18 LUFS · llit {llit} dB sota la veu")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("accio", choices=["veu", "musica", "instrumental"])
    ap.add_argument("--cap"); ap.add_argument("--pista"); ap.add_argument("--llibreria", default=str(LLIB))
    a = ap.parse_args()
    if a.accio == "veu": veu(Path(a.cap))
    elif a.accio == "musica": musica(Path(a.cap), a.pista)
    else: instrumental(a.llibreria)
