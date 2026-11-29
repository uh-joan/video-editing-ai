"""R4 · De l'esborrany de guió (escrit per Claude) a una selecció precisa, cronometrada i comprovada.

Ús:
  source tools/env.sh
  "$VEA_PY" -I tools/scripts/guio.py --cap projectes/<cap> [--esborrany 04_guio/guio_esborrany.tsv]

Llegeix
  02_entrevista/entrevista.json        paraules amb temps (Whisper)
  01_inventari/parelles_multicam.tsv, sincronia.tsv, audio_pistes.tsv
  03_recursos/cataleg_recursos.tsv
  01_inventari/moviment.json           trams on cada càmera/recurs es mou (tools/scripts/moviment.py --inventari)
  04_guio/guio_esborrany.tsv           (format a receptes/04_guio_seleccio.md)
Escriu a 04_guio/
  seleccio.tsv   llista d'esdeveniments de muntatge (pista, clip, src_in/out, rec_in/out): l'entrada de R6
  guio.md        guió per llegir i aprovar, amb temps i comprovacions
  guio.json      el mateix, per a màquina
  recursos_lliures.md  trams del catàleg encara no usats, nets de moviment, per tema (per triar inserts nous)

Regles noves (feedback de l'usuari sobre Pepita 2, 29/11/2026):
  - cap pla mogut a pantalla: si la càmera de l'entrevista es mou (reenquadrament, cop), es fa servir l'altra;
    si es mouen totes dues, és un ✘ i cal tapar-ho amb un insert;
  - cap presa repetida: cada clip de recurs una sola vegada (dos trams continus compten com un). Excepció:
    «repetir-ok» a les notes, màxim 2 usos, separats ≥ 60 s i sense compartir fotogrames;
  - cap parell d'inserts massa semblants (mateixa casa, mateixa barca…), mesurat sobre la imatge.
    Excepció: un motiu simbòlic deliberat («motiu» a les notes de tots dos, p. ex. la cadira buida) només avisa.
"""
import argparse, csv, json, re, subprocess, sys, unicodedata
from difflib import SequenceMatcher
from pathlib import Path

FPS = 25.0
P = dict(obert=13.0, pausa=0.12, marge_in=0.10, marge_out=0.25, nom_dur=5.5, titol_in=1.0, titol_out=10.2,
         solapament_tancament=4.0, credits_dur=5.0, cartela_dur=5.0,
         veu_min=270, veu_max=315, total_min=300, total_max=360, max_sense_insert=35,
         marge_moviment=0.2, semblanca_max=0.78, semblanca_avis=0.72, repetir_sep=60.0, tema_frac=0.30)


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))


def secs(x):
    x = (x or "").strip()
    if not x: return None
    if ":" in x:
        p = [float(v) for v in x.split(":")]
        while len(p) < 3: p.insert(0, 0)
        return p[0] * 3600 + p[1] * 60 + p[2]
    return float(x)


def tc(s):
    s = max(0, s); m, x = divmod(s, 60); h, m = divmod(int(m), 60)
    return f"{h:02d}:{m:02d}:{x:05.2f}" if h else f"{m:d}:{x:05.2f}"


def fr(s):  # arrodoneix a fotograma
    return round(s * FPS) / FPS


def luma(path, t):
    """Lluminositat mitjana (0–1023 en 10 bits) d'un fotograma de la font."""
    import subprocess
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{max(0, t):.2f}", "-i", path, "-frames:v", "1",
                        "-vf", "scale=160:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"YAVG=([\d.]+)", o); return float(m[-1]) if m else None


class Moviment:
    """Trams moguts de cada clip (segons de font), de 01_inventari/moviment.json."""
    def __init__(self, path):
        self.d = json.load(open(path)) if path.exists() else {}
    def mesurat(self, clip): return clip in self.d
    def trams(self, clip, s0, s1, marge=0.2):
        return [t for t in self.d.get(clip, {}).get("trams", []) if t.get("greu", True) and t["ini"] - marge < s1 and t["fi"] + marge > s0]


def descriptor(path, t):
    """Imatge reduïda (64×36) d'un fotograma: lluminositat normalitzada + histograma de color, per comparar plans."""
    import numpy as np
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.2f}", "-i", path, "-frames:v", "1",
                        "-vf", "scale=64:36:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if len(b) < 64 * 36 * 3: return None
    f = np.frombuffer(b[:64 * 36 * 3], np.uint8).reshape(36, 64, 3).astype(np.float32)
    g = f.mean(2); g = (g - g.mean()) / (g.std() + 1e-6)
    h = np.concatenate([np.histogram(f[..., c], bins=8, range=(0, 256))[0] for c in range(3)]).astype(float); h /= h.sum()
    return g.ravel().tolist(), h.tolist()


def semblanca(d1, d2):
    import numpy as np
    g1, h1 = np.array(d1[0]), np.array(d1[1]); g2, h2 = np.array(d2[0]), np.array(d2[1])
    return 0.6 * float((g1 * g2).mean()) + 0.4 * float(np.minimum(h1, h2).sum())


def troba(words, frase, ref, final=False, finestra=8.0):
    """Busca la frase (primeres o últimes paraules) a prop del timecode de referència (±finestra s).
    Penalitza lleugerament la distància, perquè una frase repetida es resolgui per la més propera."""
    toks = [norm(t) for t in frase.split() if norm(t)]
    if not toks: return None, 0
    cand = [w for w in words if ref - finestra <= w[1] <= ref + finestra]
    best = (-1, None, 0)
    q = " ".join(toks); n = len(toks)
    for k in range(len(cand)):
        for L in (n - 1, n, n + 1):
            seg = cand[k:k + L]
            if len(seg) < max(1, L): continue
            r = SequenceMatcher(None, q, " ".join(w[0] for w in seg), autojunk=False).ratio()
            t = seg[-1][2] if final else seg[0][1]
            sc = r - 0.004 * abs(t - ref)
            if sc > best[0]: best = (sc, t, r)
    return (best[1], best[2]) if best[1] is not None else (None, 0)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cap", required=True)
    ap.add_argument("--esborrany", default="04_guio/guio_esborrany.tsv")
    a = ap.parse_args(); cap = Path(a.cap); out = cap / "04_guio"; out.mkdir(exist_ok=True)

    ent = json.load(open(cap / "02_entrevista/entrevista.json"))
    words = [(norm(w["word"]), w["start"], w["end"], w["word"]) for s in ent["segments"] for w in s.get("words", []) if norm(w["word"])]
    font = ent.get("_font", {})
    inv = cap / "01_inventari"
    par = list(csv.DictReader(open(inv / "parelles_multicam.tsv"), delimiter="\t"))[0]
    rec = [l.split("\t") for l in (inv / "audio_pistes.tsv").read_text().splitlines()[1:] if l.endswith("SÍ")]
    camB = rec[0][0] if rec else par["clip_b"]           # B = la de la veu (general fix a la sèrie)
    camA = par["clip_a"] if camB in par["clip_b"].split("|") else par["clip_b"]   # pot ser "clip1|clip2" (càmera partida)
    segA = []   # (clip, desfasament, ref_ini, ref_fi): t_clip = t_ref + desfasament
    if (inv / "sincronia.tsv").exists():
        for r in csv.DictReader(open(inv / "sincronia.tsv"), delimiter="\t"):
            if r["clip_altre"] in camA.split("|"):
                segA.append((r["clip_altre"], float(r["desfasament_s"]), float(r.get("ref_ini_s") or -1e9), float(r.get("ref_fi_s") or 1e9)))
    if not segA: segA = [(camA.split("|")[0], 0.0, -1e9, 1e9)]
    off = segA[0][1]
    def seg_a(s0, s1):
        return next(((c, o) for c, o, i, f in segA if i + 0.04 <= s0 and s1 <= f - 0.04), None)
    pista_veu = int(rec[0][1]) if rec else 1
    cat = list(csv.DictReader(open(cap / "03_recursos/cataleg_recursos.tsv"), delimiter="\t"))
    inv_rows = {x["clip"]: x for x in json.load(open(inv / "inventari.json"))}
    mov = Moviment(inv / "moviment.json")
    if not mov.d: print("AVÍS: no hi ha 01_inventari/moviment.json; no es poden evitar els plans moguts (moviment.py --inventari)")

    rows = list(csv.DictReader(open(cap / a.esborrany), delimiter="\t"))
    avis = []
    veus, ins, obert, tanc = [], [], [], []
    for r in rows:
        t = (r.get("tipus") or "").strip()
        if t == "veu": veus.append(r)
        elif t == "insert": ins.append(r)
        elif t == "obert": obert.append(r)
        elif t == "tancament": tanc.append(r)

    # 1) Ajusta cada fragment de veu a les paraules
    for r in veus:
        ei, eo = secs(r["ent_in"]), secs(r["ent_out"])
        s, sc1 = troba(words, r.get("text_inici", ""), ei)
        e, sc2 = troba(words, r.get("text_fi", ""), eo, final=True)
        if s is None or sc1 < 0.7: avis.append(f"{r['id']}: no trobo bé l'inici «{r.get('text_inici')}» (puntuació {sc1:.2f}); faig servir {r['ent_in']}"); s = ei
        if e is None or sc2 < 0.7: avis.append(f"{r['id']}: no trobo bé el final «{r.get('text_fi')}» (puntuació {sc2:.2f}); faig servir {r['ent_out']}"); e = eo
        # marge, però sense passar de la meitat del silenci amb la paraula veïna (perquè no s'hi escoli)
        prev_end = max((w[2] for w in words if w[2] <= s + 0.01), default=s - 1)
        next_start = min((w[1] for w in words if w[1] >= e - 0.01), default=e + 1)
        r["src_in"] = fr(max(s - P["marge_in"], (prev_end + s) / 2))
        r["src_out"] = fr(min(e + P["marge_out"], (e + next_start) / 2))
        if r["src_out"] <= r["src_in"]: avis.append(f"{r['id']}: el final és abans de l'inici"); r["src_out"] = r["src_in"] + 1
        r["text"] = "".join(w[3] for w in words if w[1] >= r["src_in"] - 0.05 and w[2] <= r["src_out"] + 0.05).strip()

    # 1b) Comprovacions de la veu: solapaments a la font i mida dels fragments
    for p, q in zip(veus, veus[1:]):
        if p["src_in"] <= q["src_in"] < p["src_out"]:
            avis.append(f"{p['id']}/{q['id']}: es solapen a l'entrevista ({tc(q['src_in'])} < {tc(p['src_out'])}); retallo {p['id']}")
            p["src_out"] = q["src_in"]
    for r in veus:
        d = r["src_out"] - r["src_in"]
        if d < 2.0 or d > 25.0: avis.append(f"{r['id']}: fa {d:.1f} s (la regla és 3–20 s)")

    # 2) Línia de temps: obert → veus encadenades → tancament
    ev = []
    t = 0.0
    for r in obert:
        d = float(r["durada_s"]); ev.append(dict(pista="V3", tipus="obert", id=r.get("id", ""), clip=r["clip"], src_in=float(r["in_s"]), src_out=float(r["in_s"]) + d, rec_in=t, rec_out=t + d, text=r.get("notes", ""))); t += d
    t = max(t, P["obert"]) if obert else P["obert"]
    for r in veus:
        d = r["src_out"] - r["src_in"]
        r.update(rec_in=fr(t), rec_out=fr(t + d)); t += d + P["pausa"]
    veu_fi = veus[-1]["rec_out"] if veus else t
    byid = {r["id"]: r for r in veus}

    # 3) Inserts sobre la veu
    for r in ins:
        v = byid.get(r.get("sobre", "").strip())
        if not v: avis.append(f"{r.get('id')}: «sobre={r.get('sobre')}» no és cap fragment de veu"); continue
        d = float(r["durada_s"]); pos = (r.get("posicio") or "inici").strip()
        if pos == "inici": ri = v["rec_in"]
        elif pos == "final": ri = v["rec_out"] - d
        elif pos == "tall": ri = v["rec_out"] - d / 2
        elif pos == "tot": ri, d = v["rec_in"], v["rec_out"] - v["rec_in"]
        elif pos.startswith("+"): ri = v["rec_in"] + float(pos[1:])
        else: ri = v["rec_in"] + (v["rec_out"] - v["rec_in"] - d) / 2
        ev.append(dict(pista="V3", tipus="insert", id=r.get("id", ""), clip=r["clip"], src_in=float(r["in_s"]), src_out=float(r["in_s"]) + d, rec_in=fr(ri), rec_out=fr(ri + d), sobre=v["id"], text=r.get("notes", "")))
    # inserts consecutius sobre el mateix fragment: encadena'ls si se solapen; si són de fragments diferents, avisa
    v3 = sorted([e for e in ev if e["tipus"] in ("insert", "obert")], key=lambda e: e["rec_in"])
    for p, q in zip(v3, v3[1:]):
        if q["rec_in"] < p["rec_out"] - 0.04:
            if q.get("sobre") and q.get("sobre") == p.get("sobre"):
                sh = p["rec_out"] - q["rec_in"]; q["rec_in"] += sh; q["rec_out"] += sh
            else:
                avis.append(f"{p.get('id')}/{q.get('id')}: inserts solapats a {tc(q['rec_in'])}; retallo {p.get('id')}")
                p["rec_out"] = q["rec_in"]; p["src_out"] = p["src_in"] + (p["rec_out"] - p["rec_in"])

    # 3b) Càmeres: un cop situats els inserts. Els fragments tapats del tot no compten; els visibles alternen
    #     començant per la B (el rètol va sobre el pla general). Una càmera forçada (A/B) es respecta.
    cob = sorted((e["rec_in"], e["rec_out"]) for e in ev if e["pista"] == "V3")
    def tapat(i, o):
        cur, tot = i, 0.0
        for a_, b_ in cob:
            if b_ <= cur or a_ >= o: continue
            if a_ > cur + 0.05: return False
            cur = max(cur, b_)
            if cur >= o - 0.05: return True
        return cur >= o - 0.05
    def visibles(i, o):
        """Sub-trams de [i, o) que no tapa cap insert."""
        res, cur = [], i
        for a_, b_ in cob:
            if b_ <= cur or a_ >= o: continue
            if a_ > cur: res.append((cur, a_))
            cur = max(cur, b_)
        if cur < o: res.append((cur, o))
        return [(x, y) for x, y in res if y - x > 0.04]
    last_cam = None
    for r in veus:
        forc = (r.get("camera") or "auto").strip().upper()
        if forc in ("A", "B"): cam = forc
        elif tapat(r["rec_in"], r["rec_out"]): cam = last_cam or "B"
        else: cam = "B" if last_cam in (None, "A") else "A"
        sa = seg_a(r["src_in"], r["src_out"])
        if cam == "A" and not sa:   # la càmera A no cobreix aquest tram (s'havia aturat o canviava de fitxer)
            avis.append(f"{r['id']}: la càmera A no cobreix {tc(r['src_in'])}–{tc(r['src_out'])}; faig servir la B")
            cam = "B"
        if cam == "A" and not tapat(r["rec_in"], r["rec_out"]):
            # la càmera A pot estar tapada o apuntant a terra (p. ex. a la prèvia): compara la lluminositat amb la B
            ya = luma(inv_rows[sa[0]]["fitxer"], (r["src_in"] + r["src_out"]) / 2 + sa[1])
            yb = luma(inv_rows[camB]["fitxer"], (r["src_in"] + r["src_out"]) / 2)
            if ya is not None and yb and ya < 0.45 * yb:
                avis.append(f"{r['id']}: la càmera A és fosca en aquest tram (lluminositat {ya:.0f} vs {yb:.0f} de la B); faig servir la B")
                cam = "B"
        # plans moguts: mira només els trossos visibles (no tapats per un insert) del fragment i la pausa següent
        nxt = veus[veus.index(r) + 1]["rec_in"] if r is not veus[-1] else r["rec_out"]
        vis_trams = visibles(r["rec_in"], nxt)
        def moguts(c):
            if c == "A" and not sa: return ["no cobreix"]
            clip_, so_ = (camB, 0.0) if c == "B" else sa
            out_ = []
            for vi, vo in vis_trams:
                s0 = r["src_in"] + so_ + (vi - r["rec_in"]); s1 = s0 + (vo - vi)
                out_ += mov.trams(clip_, s0, s1, P["marge_moviment"])
            return out_
        m_cam = moguts(cam)
        if m_cam:
            alt = "A" if cam == "B" else "B"
            m_alt = moguts(alt) if not (alt == "A" and not sa) else ["no cobreix"]
            if alt == "A" and not m_alt:
                ya = luma(inv_rows[sa[0]]["fitxer"], (r["src_in"] + r["src_out"]) / 2 + sa[1])
                yb = luma(inv_rows[camB]["fitxer"], (r["src_in"] + r["src_out"]) / 2)
                if ya is not None and yb and ya < 0.45 * yb: m_alt = ["fosca"]
            desc = ", ".join(dict.fromkeys(f"{t['ini']:.1f}–{t['fi']:.1f}" for t in m_cam if isinstance(t, dict)))
            if not m_alt:
                avis.append(f"{r['id']}: la càmera {cam} es mou ({desc} s de font); faig servir la {alt}")
                cam = alt
            else:
                r["mogut"] = f"càmera {cam} es mou a {desc} s de font i la {alt} tampoc serveix"
        if not tapat(r["rec_in"], r["rec_out"]) or forc in ("A", "B"): last_cam = cam
        r["cam"] = cam
        if cam == "B": clip, so = camB, 0.0
        else: clip, so = sa
        ev.append(dict(pista="A1", tipus="veu", id=r["id"], clip=camB, src_in=r["src_in"], src_out=r["src_out"], rec_in=r["rec_in"], rec_out=r["rec_out"], text=r["text"], bloc=r.get("bloc", ""), audio_pista=pista_veu))
        # la imatge cobreix també la pausa fins al fragment següent (si no, hi ha 3 fotogrames negres a cada tall)
        ev.append(dict(pista="V2" if cam == "B" else "V1", tipus=f"entrevista-{cam}", id=r["id"], clip=clip, src_in=r["src_in"] + so,
                       src_out=r["src_in"] + so + (nxt - r["rec_in"]), rec_in=r["rec_in"], rec_out=nxt, zoom=r.get("zoom", "")))

    # 4) Tancament i grafisme
    t = veu_fi - P["solapament_tancament"]
    for r in tanc:
        d = float(r["durada_s"]); ev.append(dict(pista="V3", tipus="tancament", id=r.get("id", ""), clip=r["clip"], src_in=float(r["in_s"]), src_out=float(r["in_s"]) + d, rec_in=fr(t), rec_out=fr(t + d), text=r.get("notes", ""))); t += d
    cred_in = veu_fi + 1.0; fi_imatge = max(t, cred_in + P["credits_dur"])
    total = fi_imatge + P["cartela_dur"]
    # primer moment amb la cara visible (cap insert a sobre) → rètol de nom
    cobert = sorted((e["rec_in"], e["rec_out"]) for e in ev if e["pista"] == "V3")
    def visible(x): return not any(i - 0.02 <= x < o for i, o in cobert)
    # el rètol va sobre el primer pla general (càmera B) visible almenys 3 s
    def cam_at(x): return next((v["cam"] for v in veus if v["rec_in"] <= x < v["rec_out"]), None)
    nom_in = next((x for x in [veus[0]["rec_in"] + k * 0.25 for k in range(int((veu_fi - veus[0]["rec_in"]) * 4))]
                   if visible(x) and visible(x + 3) and cam_at(x) == "B" and cam_at(x + 3) == "B"), veus[0]["rec_in"]) if veus else P["obert"]
    ev += [dict(pista="V4", tipus="grafic-titol", rec_in=P["titol_in"], rec_out=P["titol_out"], fosa="12/12"),
           dict(pista="V4", tipus="grafic-nom", rec_in=fr(nom_in), rec_out=fr(nom_in + P["nom_dur"]), fosa="11/11"),
           dict(pista="V5", tipus="grafic-mosca", rec_in=P["titol_out"], rec_out=fr(veu_fi), fosa="0/0"),
           dict(pista="V4", tipus="grafic-degradat", rec_in=fr(cred_in), rec_out=fr(fi_imatge), fosa="11/0"),
           dict(pista="V5", tipus="grafic-credits", rec_in=fr(cred_in), rec_out=fr(fi_imatge), fosa="12/0"),
           dict(pista="V4", tipus="grafic-cartela", rec_in=fr(fi_imatge), rec_out=fr(total), fosa="0/11"),
           dict(pista="A2", tipus="musica", rec_in=0.0, rec_out=fr(total), fosa="0/32", text="pista instrumental de la llibreria (R9)")]

    # 5) Comprovacions
    ok = []
    veu_tot = sum(r["src_out"] - r["src_in"] for r in veus)
    def chk(cond, txt): ok.append(("✔" if cond else "✘") + " " + txt)
    chk(P["veu_min"] <= veu_tot <= P["veu_max"], f"Veu total {tc(veu_tot)} (objectiu {tc(P['veu_min'])}–{tc(P['veu_max'])})")
    chk(P["total_min"] <= total <= P["total_max"], f"Durada total {tc(total)} (objectiu 5:00–6:00)")
    mv = []
    for i_, o_ in sorted((e["rec_in"], e["rec_out"]) for e in ev if e["pista"] == "V3"):
        if mv and i_ <= mv[-1][1]: mv[-1][1] = max(mv[-1][1], o_)
        else: mv.append([i_, o_])
    ins_t = sum(o_ - i_ for i_, o_ in mv)
    pct = 100 * ins_t / total
    chk(30 <= pct <= 45, f"Inserts i dron: {pct:.0f} % de la pantalla (referència ~39 %)")
    # forats sense insert durant la veu
    gaps, cur = [], veus[0]["rec_in"] if veus else 0
    for i, o in cobert:
        if i > cur: gaps.append((cur, i))
        cur = max(cur, o)
    if veus and veu_fi > cur: gaps.append((cur, veu_fi))
    llargs = [g for g in gaps if g[1] - g[0] > P["max_sense_insert"]]
    chk(not llargs, f"Cap tram de més de {P['max_sense_insert']} s sense insert" + (": " + ", ".join(f"{tc(x)}–{tc(y)}" for x, y in llargs) if llargs else ""))
    # talls dins la mateixa càmera sense tapar
    salts = []
    for p, q in zip(veus, veus[1:]):
        if p["cam"] == q["cam"] and visible(q["rec_in"]) and visible(q["rec_in"] - 0.05):
            salts.append(f"{p['id']}→{q['id']} ({tc(q['rec_in'])})")
    chk(not salts, "Cap tall dins la mateixa càmera sense tapar" + (": " + ", ".join(salts) if salts else ""))
    # inserts dins trams útils del catàleg
    mals = []
    for e in ev:
        if e["pista"] != "V3": continue
        tr = [c for c in cat if c["clip"] == e["clip"]]
        if not tr: mals.append(f"{e.get('id')} {e['clip']} (fora del catàleg)"); continue
        good = any(float(c["in_s"] or 0) - 1 <= e["src_in"] and e["src_out"] <= float(c["out_s"] or 0) + 1 and c["qualitat"] != "dolent" for c in tr)
        if not good: mals.append(f"{e.get('id')} {e['clip']} {e['src_in']:.0f}–{e['src_out']:.0f} s")
    chk(not mals, "Tots els inserts són dins trams útils del catàleg" + (": " + "; ".join(mals) if mals else ""))

    # 5b) Plans moguts a pantalla (feedback Pepita 2)
    mog = [f"{r['id']} a {tc(r['rec_in'])}: {r['mogut']}" for r in veus if r.get("mogut")]
    for e in ev:
        if e["pista"] != "V3": continue
        if not mov.mesurat(e["clip"]): mog.append(f"{e.get('id')} {e['clip']}: sense mesurar (moviment.py --inventari --clips {e['clip']})"); continue
        t_ = mov.trams(e["clip"], e["src_in"], e["src_out"], 0.0)
        if t_: mog.append(f"{e.get('id')} `{e['clip']}` a {tc(e['rec_in'])}: sacsejada a " + ", ".join(f"{t['ini']:.1f}–{t['fi']:.1f} s" for t in t_))
    chk(not mog, "Cap pla mogut a pantalla (entrevista ni inserts)" + (": " + "; ".join(mog) if mog else ""))

    # 5c) Repeticions: cada presa una vegada (dos trams continus del mateix clip compten com un)
    v3 = sorted([e for e in ev if e["pista"] == "V3"], key=lambda e: e["rec_in"])
    usos = {}
    for e in v3:
        u = usos.setdefault(e["clip"], [])
        if u and abs(u[-1]["src_out"] - e["src_in"]) < 0.1 and abs(u[-1]["rec_out"] - e["rec_in"]) < 0.1:
            u[-1] = dict(u[-1], src_out=e["src_out"], rec_out=e["rec_out"], ids=u[-1]["ids"] + [e.get("id")])
        else: u.append(dict(e, ids=[e.get("id")]))
    reps = []
    for clip, u in usos.items():
        if len(u) < 2: continue
        ok_rep = all("repetir-ok" in (x.get("text") or "") for x in u) and len(u) == 2
        sep = u[1]["rec_in"] - u[0]["rec_out"]
        comp = u[0]["src_in"] < u[1]["src_out"] and u[1]["src_in"] < u[0]["src_out"]
        if not ok_rep or sep < P["repetir_sep"] or comp:
            reps.append(f"`{clip}` {len(u)} vegades (" + ", ".join(f"{'+'.join(x['ids'])} a {tc(x['rec_in'])}" for x in u) + ")" + (" amb els mateixos fotogrames" if comp else ""))
    chk(not reps, "Cap presa repetida" + (": " + "; ".join(reps) if reps else ""))

    # 5d) Semblança visual entre inserts (mateixa casa, mateixa barca…), sobre el fotograma central de la font
    cache_f = out / ".descriptors.json"
    cache = json.load(open(cache_f)) if cache_f.exists() else {}
    desc = []
    for e in v3:
        if e["tipus"] == "tancament": continue
        k = f"{e['clip']}@{(e['src_in'] + e['src_out']) / 2:.1f}"
        if k not in cache and e["clip"] in inv_rows:
            cache[k] = descriptor(inv_rows[e["clip"]]["fitxer"], (e["src_in"] + e["src_out"]) / 2)
        if cache.get(k): desc.append((e, cache[k]))
    json.dump(cache, open(cache_f, "w"))
    sembl, sembl_av = [], []
    for i_ in range(len(desc)):
        for j_ in range(i_ + 1, len(desc)):
            (e1, d1), (e2, d2) = desc[i_], desc[j_]
            if e1["clip"] == e2["clip"] and e1["src_out"] == e2["src_in"]: continue
            sc = semblanca(d1, d2)
            txt = f"{e1.get('id')} ({tc(e1['rec_in'])}) ~ {e2.get('id')} ({tc(e2['rec_in'])}) {sc:.2f}"
            motiu = "motiu" in (e1.get("text") or "") and "motiu" in (e2.get("text") or "")
            if sc >= P["semblanca_max"] and not motiu: sembl.append(txt)
            elif sc >= P["semblanca_avis"]: sembl_av.append(txt)
    chk(not sembl, "Cap parell d'inserts massa semblants" + (": " + "; ".join(sembl) if sembl else ""))
    if sembl_av: avis.append("Inserts força semblants (mira'ls): " + "; ".join(sembl_av))
    # varietat de temes: tema principal del catàleg
    tema = {}
    for e in v3:
        if e["tipus"] in ("obert", "tancament"): continue
        c = next((c for c in cat if c["clip"] == e["clip"] and float(c["in_s"] or 0) - 1 <= e["src_in"] <= float(c["out_s"] or 0) + 1), None)
        t0 = (c["temes"].split(",")[0].strip() if c and c["temes"] else "?")
        tema.setdefault(t0, []).append(e.get("id"))
    n_ins = sum(len(v) for v in tema.values()); tmax = max(3, int(P["tema_frac"] * n_ins))
    massa = {t: ids for t, ids in tema.items() if len(ids) > tmax}
    chk(not massa, f"Varietat: cap tema principal en més del {P['tema_frac']:.0%} dels inserts (màx. {tmax} de {n_ins})" + (": " + "; ".join(f"{t} ×{len(ids)} ({', '.join(ids)})" for t, ids in massa.items()) if massa else ""))
    av_par = [x for x in avis if "no trobo" in x or "final és abans" in x]
    chk(not av_par, f"Fragments de veu ajustats a les paraules ({len(veus)} fragments)" + (f": {len(av_par)} sense trobar" if av_par else ""))

    # 6) Sortides
    ev.sort(key=lambda e: (e["rec_in"], e["pista"]))
    cols = ["rec_in", "rec_out", "pista", "tipus", "id", "clip", "src_in", "src_out", "sobre", "zoom", "fosa", "audio_pista", "bloc", "text"]
    with open(out / "seleccio.tsv", "w") as f:
        f.write("\t".join(cols) + "\n")
        for e in ev:
            f.write("\t".join((f"{e[c]:.2f}" if isinstance(e.get(c), float) else str(e.get(c, ""))).replace("\t", " ") for c in cols) + "\n")
    json.dump(dict(parametres=P, camA=camA, camB=camB, desfasament_A=off, events=ev, comprovacions=ok, avisos=avis), open(out / "guio.json", "w"), ensure_ascii=False, indent=1)

    L = [f"# Guió · {cap.name}", "", f"Entrevista: càmera B `{camB}` (veu, pista {pista_veu}) · càmera A `{camA}` (desfasament {off:+.2f} s)", "",
         "## Comprovacions", ""] + [f"- {x}" for x in ok] + ([""] + ["**Avisos:**"] + [f"- {x}" for x in avis] if avis else []) + ["", "## Estructura", ""]
    L += [f"| Temps | Pista | Què |", "|---|---|---|"]
    for e in ev:
        if e["tipus"] in ("obert", "tancament"): L.append(f"| {tc(e['rec_in'])}–{tc(e['rec_out'])} | V3 | {e['tipus']}: `{e['clip']}` {e['src_in']:.1f}–{e['src_out']:.1f} s {e.get('text', '')} |")
        elif e["tipus"].startswith("grafic") or e["tipus"] == "musica": L.append(f"| {tc(e['rec_in'])}–{tc(e['rec_out'])} | {e['pista']} | {e['tipus']} |")
    L += ["", "## Discurs i inserts", ""]
    bloc = None
    for r in veus:
        if r.get("bloc") != bloc:
            bloc = r.get("bloc"); L += ["", f"### {bloc}", ""]
        L.append(f"**{r['id']}** · {tc(r['rec_in'])} · càm. {r['cam']} · entrevista {tc(r['src_in'])}–{tc(r['src_out'])} ({r['src_out'] - r['src_in']:.1f} s)  ")
        L.append(f"> {r['text']}")
        for e in ev:
            if e.get("sobre") == r["id"]: L.append(f"> ↳ *insert* `{e['clip']}` {e['src_in']:.1f}–{e['src_out']:.1f} s a {tc(e['rec_in'])} ({e['rec_out'] - e['rec_in']:.1f} s) {e.get('text', '')}")
        L.append("")
    (out / "guio.md").write_text("\n".join(L) + "\n")

    # Recursos encara lliures (trams del catàleg no usats, de qualitat i sense moviment), per tema
    usats = {e["clip"] for e in ev if e["pista"] == "V3"}
    R = [f"# Recursos lliures · {cap.name}", "", "Trams del catàleg que no surten al guió, de qualitat bona/acceptable i sense sacsejades mesurades.", ""]
    per_tema = {}
    for c in cat:
        if c["clip"] in usats or c["qualitat"] == "dolent": continue
        i_, o_ = float(c["in_s"] or 0), float(c["out_s"] or 0)
        if mov.mesurat(c["clip"]) and mov.trams(c["clip"], i_, o_, 0.0):
            nets = o_ - i_ - sum(min(o_, t["fi"]) - max(i_, t["ini"]) for t in mov.trams(c["clip"], i_, o_, 0.0))
            if nets < 3: continue
        per_tema.setdefault((c["temes"].split(",")[0].strip() or "?"), []).append(c)
    for t_, cs in sorted(per_tema.items(), key=lambda x: -len(x[1])):
        R += [f"## {t_} ({len(cs)})", "", "| clip | in–out | escala | lloc | acció | moviment | qualitat |", "|---|---|---|---|---|---|---|"]
        for c in cs:
            mt = mov.trams(c["clip"], float(c["in_s"] or 0), float(c["out_s"] or 0), 0.0) if mov.mesurat(c["clip"]) else None
            mtxt = "sense mesurar" if mt is None else ("net" if not mt else "sacsejades a " + ", ".join(f"{x['ini']:.0f}–{x['fi']:.0f}" for x in mt))
            R.append(f"| {c['clip']} | {c['in_s']}–{c['out_s']} | {c['escala']} | {c['lloc']} | {c['accio']} | {c['moviment_camera']} · {mtxt} | {c['qualitat']} |")
        R.append("")
    (out / "recursos_lliures.md").write_text("\n".join(R) + "\n")
    print("\n".join(ok)); [print("AVÍS:", x) for x in avis]


if __name__ == "__main__":
    main()
