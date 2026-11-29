"""Rutes comunes de video_edit_AI com a plugin de Claude Code.

Tres llocs:
  PLUGIN  el codi (scripts, receptes, plantilles base). Només lectura: el plugin instal·lat es pot substituir a cada versió.
  DATA    les eines d'aquesta màquina (venv, ffmpeg, model Whisper). Ve de $VEA_DATA (tools/env.sh).
  WORK    la carpeta de treball de la sèrie: projectes/, referencies/, estat/, luts/. Ve de $VEA_WORK (tools/env.sh).

Els scripts s'executen amb "-I" (mode aïllat), que no afegeix la carpeta de l'script al sys.path. Per això cada script fa:
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import rutes
"""
import os
import shutil
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2]
PLANTILLES = PLUGIN / "plantilles"
DATA = Path(os.environ.get("VEA_DATA") or Path.home() / ".claude/plugins/data/memoria-salada-gurugu")
WORK = Path(os.environ.get("VEA_WORK") or Path.cwd())
ESTAT = WORK / "estat"

# Dades amb llicència: no són al plugin. Les rutes venen de la configuració del plugin (tools/env.sh).
# Si no s'han configurat, es fan servir les còpies antigues dins el repositori, si n'hi ha.
FONTS = Path(os.environ.get("VEA_FONTS") or PLANTILLES / "fonts").expanduser()
_musica_antiga = PLANTILLES / "musica"
MUSICA = Path(os.environ.get("VEA_MUSICA") or (_musica_antiga if _musica_antiga.exists()
                                               else Path.home() / "Desktop/Tot/Memòria Salada/06_Musica")).expanduser()


def estat(nom):
    """Fitxer d'estat que l'eina reescriu (musica_usada.json, grafisme.json…): viu a WORK/estat/.
    La primera vegada es copia la versió del plugin, si n'hi ha, perquè no es perdi l'historial."""
    p = ESTAT / nom
    if not p.exists():
        ESTAT.mkdir(parents=True, exist_ok=True)
        if (PLANTILLES / nom).exists():
            shutil.copy2(PLANTILLES / nom, p)
    return p


def luts():
    """Carpeta de LUTs: les apreses a la carpeta de treball (WORK/luts) si n'hi ha; si no, les del plugin."""
    w = WORK / "luts"
    return w if any(w.glob("VEA_*.cube")) else PLANTILLES / "luts"
