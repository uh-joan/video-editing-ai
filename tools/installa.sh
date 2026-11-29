#!/bin/bash
# Prepara l'entorn del plugin memoria-salada en aquesta màquina (recepta R0, receptes/00_entorn.md).
#
# IMPORTANT (regla 4): els passos "ffmpeg", "venv" i "model" BAIXEN fitxers d'internet. Abans d'executar-los,
# Claude ha d'explicar a l'usuari què es baixarà, d'on i quina mida té, i esperar que digui que sí.
#
# Ús (des de la carpeta de treball):
#   source "<plugin>/tools/env.sh"
#   bash "$VEA_PLUGIN/tools/installa.sh" <pas> [<pas>…]      (afegeix --prova per veure què faria sense fer res)
#
# Passos:
#   carpeta   prepara la carpeta de treball: projectes/, estat/, luts/, .memoria-salada          (no baixa res)
#   ffmpeg    ffmpeg i ffprobe a $VEA_DATA/bin. Si ja n'hi ha al sistema (Homebrew) o a una còpia antiga
#             (tools/bin del repositori), els enllaça; si no, cal --de <carpeta amb ffmpeg i ffprobe>   (no baixa res)
#   venv      Python 3.12 amb mlx-whisper, huggingface_hub, Pillow i numpy a $VEA_DATA/venv          (~1,1 GB, PyPI)
#   model     model Whisper large-v3-turbo (MLX) a $VEA_DATA/models/hf                          (~1,5 GB, Hugging Face)
#   luts      copia les LUTs VEA_*.cube al directori de LUTs de Resolve (…/LUT/VEA/), si no hi són     (no baixa res)
set -u
source "$(dirname "$0")/env.sh"
PROVA=0; DE=""; PASSOS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --prova) PROVA=1 ;;
    --de) DE="$2"; shift ;;
    *) PASSOS+=("$1") ;;
  esac; shift
done
[ ${#PASSOS[@]} -eq 0 ] && { sed -n 2,20p "$0"; exit 1; }

fes() { if [ "$PROVA" = 1 ]; then printf '  (prova) %s\n' "$*"; else "$@"; fi; }
pas() { printf '\n\033[1m· %s\033[0m\n' "$1"; }

for p in "${PASSOS[@]}"; do
  case "$p" in
  carpeta)
    pas "Carpeta de treball: $VEA_WORK"
    fes mkdir -p "$VEA_WORK/projectes" "$VEA_WORK/estat" "$VEA_WORK/luts"
    fes touch "$VEA_WORK/.memoria-salada"
    echo "  Fet. Aquí aniran els capítols (projectes/<cap>) i l'estat de la sèrie (estat/)." ;;
  ffmpeg)
    pas "ffmpeg i ffprobe a $VEA_DATA/bin"
    src=""
    if [ -n "$DE" ]; then src="$DE"
    elif [ -x "$VEA_PLUGIN/tools/bin/ffmpeg" ]; then src="$VEA_PLUGIN/tools/bin"
    elif command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null; then src="$(dirname "$(command -v ffmpeg)")"; fi
    if [ -z "$src" ] || [ ! -x "$src/ffmpeg" ] || [ ! -x "$src/ffprobe" ]; then
      echo "  ✘ No trobo ffmpeg/ffprobe. Opcions (cal permís de l'usuari, baixen ~124 MB):"
      echo "    - Homebrew: brew install ffmpeg, i torna a executar aquest pas."
      echo "    - Binaris estàtics arm64 d'https://www.osxexperts.net (ffmpeg i ffprobe), i aquest pas amb --de <carpeta>."
      exit 1
    fi
    fes mkdir -p "$VEA_DATA/bin"
    fes ln -sf "$src/ffmpeg" "$VEA_DATA/bin/ffmpeg"
    fes ln -sf "$src/ffprobe" "$VEA_DATA/bin/ffprobe"
    echo "  Fet: enllaçats des de $src" ;;
  venv)
    pas "Python 3.12 i paquets a $VEA_DATA/venv (~1,1 GB de PyPI)"
    UV="$(command -v uv || echo "$HOME/.local/bin/uv")"
    if [ ! -x "$UV" ]; then echo "  ✘ Falta uv (https://docs.astral.sh/uv/). Instal·la'l amb permís de l'usuari i torna-hi."; exit 1; fi
    fes "$UV" venv --python 3.12 "$VEA_DATA/venv"
    fes "$UV" pip install --python "$VEA_DATA/venv/bin/python" mlx-whisper huggingface_hub pillow numpy
    echo "  Fet." ;;
  model)
    pas "Model Whisper large-v3-turbo a $VEA_DATA/models/hf (~1,5 GB de Hugging Face)"
    if [ "$PROVA" = 0 ] && [ ! -x "$VEA_DATA/venv/bin/python" ]; then echo "  ✘ Primer cal el pas venv."; exit 1; fi
    fes mkdir -p "$VEA_DATA/models/hf"
    fes env HF_HOME="$VEA_DATA/models/hf" HF_HUB_OFFLINE=0 "$VEA_DATA/venv/bin/python" -I -c \
      "from huggingface_hub import snapshot_download as s; s('mlx-community/whisper-large-v3-turbo')"
    echo "  Fet." ;;
  luts)
    DEST="/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT/VEA"
    pas "LUTs de la sèrie a $DEST"
    if [ ! -d "/Library/Application Support/Blackmagic Design/DaVinci Resolve" ]; then echo "  ✘ No trobo DaVinci Resolve instal·lat."; exit 1; fi
    ORIG="$VEA_PLUGIN/plantilles/luts"; ls "$VEA_WORK/luts"/VEA_*.cube >/dev/null 2>&1 && ORIG="$VEA_WORK/luts"
    fes mkdir -p "$DEST"
    n=0
    for f in "$ORIG"/VEA_*.cube; do
      if [ ! -f "$DEST/$(basename "$f")" ]; then fes cp "$f" "$DEST/"; n=$((n+1)); fi
    done
    echo "  Fet: $n LUTs noves des de $ORIG (les que ja hi eren no es toquen)." ;;
  *) echo "Pas desconegut: $p (carpeta, ffmpeg, venv, model, luts)"; exit 1 ;;
  esac
done
