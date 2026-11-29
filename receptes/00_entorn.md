# R0 · Entorn

**Objectiu:** tenir a punt totes les eines que fan servir les receptes, en una ubicació permanent fora del plugin (que es pot substituir a cada versió), i poder comprovar-les amb una sola ordre.

**Skill:** `/memoria-salada:entorn` · **Scripts:** `tools/check_env.sh` (comprova) i `tools/installa.sh` (instal·la)

## Què hi ha

| Peça | On | Per a què |
|---|---|---|
| Codi: scripts, receptes, format, plantilles base | el plugin (`$VEA_PLUGIN`, només lectura) | Tot el sistema |
| ffmpeg / ffprobe | `$VEA_DATA/bin/` | Metadades, talls, fotogrames, àudio, sonoritat |
| Python 3.12 (venv) | `$VEA_DATA/venv/` | mlx-whisper, Pillow, numpy |
| Model Whisper large-v3-turbo (MLX) | `$VEA_DATA/models/hf/` | Transcripció local en català, sense xarxa |
| Capítols i estat de la sèrie | carpeta de treball (`$VEA_WORK`): `projectes/`, `estat/`, `luts/` | Dades de cada capítol; música ja usada; LUTs apreses |
| Variables d'entorn | `tools/env.sh` | Rutes de tot l'anterior + API de Resolve |
| Configuració | `/plugin configure memoria-salada@gurugu` | Disc del material, música, fonts, servidor MCP |
| Servidor MCP de Resolve | per defecte `~/mcp/davinci-resolve-mcp` (l'arrenca el plugin, `.mcp.json`) | Control de DaVinci Resolve Studio |
| Fonts i música de la sèrie | fora del plugin (tenen llicència) | Grafisme i banda sonora |

`$VEA_DATA` és la carpeta de dades del plugin (`~/.claude/plugins/data/memoria-salada-…`): es conserva quan s'actualitza el plugin i s'esborra si es desinstal·la. Si hi ha una instal·lació antiga dins el repositori (`tools/venv`, `tools/bin`), `env.sh` la fa servir mentre no n'hi hagi cap a `$VEA_DATA`.

## Ús

```bash
source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"     # a cada ordre
bash "$VEA_PLUGIN/tools/check_env.sh"           # comprova-ho tot (només lectura)
```

`check_env.sh` mostra en verd el que funciona, en groc els avisos (Resolve tancat, disc desconnectat, fonts no configurades) i en vermell el que falta, amb la manera d'arreglar-ho. Acaba amb codi d'error si hi ha cap vermell.

## Requisits de DaVinci Resolve

- **Studio** (la versió gratuïta no deixa controlar Resolve des de fora).
- *Preferences › General › External scripting using* = **Local**.
- Ha d'estar **obert** per a les receptes R5–R9.

## Instal·lar l'entorn des de zero

Des de la carpeta de treball (els passos `venv` i `model` baixen coses: cal permís de l'usuari abans):
```bash
source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"
bash "$VEA_PLUGIN/tools/installa.sh" carpeta ffmpeg luts      # no baixa res
bash "$VEA_PLUGIN/tools/installa.sh" venv model               # ~2,6 GB
```
Si no hi ha ffmpeg al sistema: `brew install ffmpeg`, o binaris estàtics arm64 d'https://www.osxexperts.net amb `installa.sh ffmpeg --de <carpeta>`.

## Espai

~2,8 GB en total (el model 1,5 GB, el venv 1,1 GB, els binaris 124 MB).
