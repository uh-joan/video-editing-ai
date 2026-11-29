# R0 · Entorn

**Objectiu:** tenir a punt totes les eines que fan servir les receptes, en una ubicació permanent dins el projecte, i poder comprovar-les amb una sola ordre.

**Skill:** `/entorn` · **Script:** `tools/check_env.sh`

## Què hi ha

| Peça | On | Per a què |
|---|---|---|
| ffmpeg / ffprobe 9.1 (arm64, estàtics) | `tools/bin/` | Metadades, talls, fotogrames, àudio, sonoritat |
| Python 3.12 (venv) | `tools/venv/` | mlx-whisper, Pillow, numpy |
| Model Whisper large-v3-turbo (MLX) | `tools/models/hf/` | Transcripció local en català, sense xarxa |
| Variables d'entorn | `tools/env.sh` | Rutes de tot l'anterior + API de Resolve |
| Scripts | `tools/scripts/` | Transcripció, alineació, informes |
| Servidor MCP de Resolve | `~/mcp/davinci-resolve-mcp` | Control de DaVinci Resolve Studio |
| Fonts i plantilles de la sèrie | `plantilles/` | Grafisme regenerat per codi |

El Python base és el de `~/.local/share/uv/python/cpython-3.12…`, instal·lat amb `uv` a la sessió de DaVinci.

## Ús

```bash
source tools/env.sh        # a cada terminal o script
tools/check_env.sh         # comprova-ho tot (només lectura)
```

`check_env.sh` mostra en verd el que funciona, en groc els avisos (Resolve tancat, SSD desconnectat) i en vermell el que falta, amb la manera d'arreglar-ho. Acaba amb codi d'error si hi ha cap vermell.

## Requisits de DaVinci Resolve

- **Studio** (la versió gratuïta no deixa controlar Resolve des de fora).
- *Preferences › General › External scripting using* = **Local**.
- Ha d'estar **obert** per a les receptes R5–R9.

## Reconstruir l'entorn des de zero

```bash
mkdir -p tools/bin tools/models
# ffmpeg / ffprobe arm64: https://www.osxexperts.net (ffmpeg91arm.zip, ffprobe91arm.zip) → tools/bin
~/.local/bin/uv venv --python 3.12 tools/venv
~/.local/bin/uv pip install --python tools/venv/bin/python mlx-whisper huggingface_hub pillow numpy
HF_HOME=tools/models/hf tools/venv/bin/python -c "from huggingface_hub import snapshot_download as s; s('mlx-community/whisper-large-v3-turbo')"
```

## Espai

~2,8 GB en total (el model 1,5 GB, el venv 1,1 GB, els binaris 124 MB).
