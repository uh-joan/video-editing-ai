"""Crea l'estructura d'un capítol nou a <carpeta de treball>/projectes/<nom>/ amb la seva fitxa CAPITOL.md.

Ús:
  source tools/env.sh
  "$VEA_PY" -I tools/scripts/nou_capitol.py --nom agusti2 --persona "Agustí …" --alies "#…" --titol "#…" \
      --material "/Volumes/<disc>/Agusti" "/Volumes/<disc>/Recursos …"   (rutes senceres, entre cometes)

No toca cap material (només en comprova l'existència) ni Resolve. Si la carpeta ja existeix, no sobreescriu res.
"""
import argparse, re
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent)); import rutes  # noqa: E402

ROOT = rutes.WORK
CARPETES = ["01_inventari", "02_entrevista", "03_recursos", "04_guio", "05_grafisme", "06_audio", "07_resolve", "08_render"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nom", required=True, help="nom curt, en minúscules i sense espais (p. ex. agusti2)")
    ap.add_argument("--persona", default="(per confirmar)")
    ap.add_argument("--alies", default="(per confirmar)")
    ap.add_argument("--titol", default="(per decidir)")
    ap.add_argument("--projecte", help="nom del projecte de Resolve (per defecte: <Nom>_AI)")
    ap.add_argument("--material", nargs="*", default=[], help="carpetes de material (entrevista, recursos, arxiu)")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9_]+", a.nom):
        raise SystemExit("El nom ha de ser en minúscules, sense espais ni accents (p. ex. agusti2)")
    cap = ROOT / "projectes" / a.nom
    nou = not cap.exists()
    for c in CARPETES: (cap / c).mkdir(parents=True, exist_ok=True)
    (ROOT / ".memoria-salada").touch()  # marca la carpeta de treball (tools/env.sh la busca)
    falten = [m for m in a.material if not Path(m).exists()]
    fitxa = cap / "CAPITOL.md"
    if not fitxa.exists():
        projecte = a.projecte or f"{a.nom.capitalize()}_AI"
        mat = "<br>".join(f"`{m}`" for m in a.material) or "(per indicar)"
        txt = (rutes.PLANTILLES / "CAPITOL_plantilla.md").read_text().format(
            nom=a.nom, persona=a.persona, alies=a.alies, titol=a.titol, projecte=projecte, material=mat)
        fitxa.write_text(txt)
    print(f"{'Creat' if nou else 'Ja existia'}: {cap.relative_to(ROOT)}/ ({', '.join(CARPETES)})")
    print(f"Fitxa: {fitxa.relative_to(ROOT)}")
    if falten: print("AVÍS: no trobo aquestes carpetes de material (l'SSD està connectat?):", *falten, sep="\n  ")
    print("Següent pas: skill /memoria-salada:inventari (o /memoria-salada:capitol per fer-ho tot).")


if __name__ == "__main__":
    main()
