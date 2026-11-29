import json, sys
aud, out = sys.argv[1], sys.argv[2]
rows = json.load(open(f"{aud}/alineacio.json"))
ent = json.load(open(f"{aud}/entrevista.json"))
fin = json.load(open(f"{aud}/final.json"))

def tc(s):
    s = max(0, s); m, sec = divmod(int(s), 60); h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{sec:02d}"

# 1) merge into continuous takes (an "edit" whenever source jumps)
takes = []
for r in rows:
    if takes and 0 <= r["e_ini"] - takes[-1]["e_fi"] < 1.2 and r["f_ini"] - takes[-1]["f_fi"] < 1.5:
        t = takes[-1]; t["e_fi"] = r["e_fi"]; t["f_fi"] = r["f_fi"]; t["text"] += " " + r["text"]; t["score"] = min(t["score"], r["score"])
    else:
        takes.append(dict(r))
with open(f"{out}/seleccio_entrevista.tsv", "w") as f:
    f.write("n\tfinal_inici\tfinal_fi\tentrevista_inici\tentrevista_fi\tdurada_s\tconfianca\ttext\n")
    for i, t in enumerate(takes, 1):
        f.write(f"{i}\t{tc(t['f_ini'])}\t{tc(t['f_fi'])}\t{tc(t['e_ini'])}\t{tc(t['e_fi'])}\t{t['e_fi']-t['e_ini']:.1f}\t{t['score']}\t{t['text']}\n")

used = [(r["e_ini"] - 0.3, r["e_fi"] + 0.3) for r in rows if r["score"] >= 0.75]
def is_used(a, b):
    return any(min(b, y) - max(a, x) > 0.4 * (b - a) for x, y in used)

# 2) full interview transcript with marks
with open(f"{out}/transcripcio_entrevista.txt", "w") as f:
    f.write("Transcripció automàtica (Whisper large-v3-turbo) · P1016653.MOV pista 1 (lavalier)\n")
    f.write("Timecode = temps des de l'inici del clip. ► = fragment utilitzat al muntatge final.\n\n")
    for s in ent["segments"]:
        mark = "►" if is_used(s["start"], s["end"]) else " "
        f.write(f"{mark} [{tc(s['start'])}] {s['text'].strip()}\n")

# 3) final transcript
with open(f"{out}/transcripcio_final.txt", "w") as f:
    f.write("Transcripció automàtica del muntatge final (Rossegall.mov)\n\n")
    for s in fin["segments"]:
        f.write(f"[{tc(s['start'])}] {s['text'].strip()}\n")

# stats
tot = ent["segments"][-1]["end"]
usedsec = sum(r["e_fi"] - r["e_ini"] for r in rows)
print("takes", len(takes), "frases", len(rows), "veu usada", round(usedsec), "de", round(tot), f"{100*usedsec/tot:.1f}%")
order_breaks = sum(1 for a, b in zip(takes, takes[1:]) if b["e_ini"] < a["e_fi"] - 1)
print("salts enrere (reordenacions)", order_breaks)
# gaps not used > 30 s
prev = 0
for x, y in sorted(used):
    if x - prev > 30: print("buit", tc(prev), "-", tc(x), round((x - prev)/60, 1), "min")
    prev = max(prev, y)
if tot - prev > 30: print("buit", tc(prev), "-", tc(tot))
