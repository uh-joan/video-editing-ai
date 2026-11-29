# Entorn de video_edit_AI (plugin "memoria-salada"). Ús, a cada ordre:
#   source "<ruta del plugin>/tools/env.sh"
#
# Tres llocs (vegeu docs/PLA_PLUGIN.md §4):
#   VEA_PLUGIN  el codi, només lectura (aquest repositori o la còpia instal·lada del plugin)
#   VEA_DATA    les eines d'aquesta màquina: venv, ffmpeg, model Whisper (~/.claude/plugins/data/memoria-salada-…)
#   VEA_WORK    la carpeta de treball de la sèrie (la que té projectes/ i el fitxer .memoria-salada)
VEA_PLUGIN="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)"
export VEA_PLUGIN
export VEA_ROOT="$VEA_PLUGIN"   # nom antic, per compatibilitat

# Configuració que escriu el hook d'inici (hooks/hooks.json → tools/hooks/inici.sh) a partir de la
# configuració del plugin: VEA_DATA, VEA_SSD, VEA_MUSICA, VEA_FONTS, RESOLVE_MCP.
# Les variables que ja estiguin definides tenen prioritat.
_vea_cfg=""
if [ -n "${VEA_DATA:-}" ] && [ -f "$VEA_DATA/config.sh" ]; then _vea_cfg="$VEA_DATA/config.sh"
elif [ -d "$HOME/.claude/plugins/data" ]; then
  _vea_cfg="$(find "$HOME/.claude/plugins/data" -maxdepth 2 -path '*/memoria-salada-*/config.sh' -print0 2>/dev/null | xargs -0 ls -t 2>/dev/null | head -n1)"
fi
# Cada línia del fitxer té la forma  : "${VEA_SSD:=/Volumes/Extreme SSD}"; export VEA_SSD  (només omple les buides).
# shellcheck disable=SC1090
if [ -n "$_vea_cfg" ]; then . "$_vea_cfg"; fi
unset _vea_cfg
export VEA_DATA="${VEA_DATA:-$HOME/.claude/plugins/data/memoria-salada-gurugu}"

# Carpeta de treball: puja des de la carpeta actual fins a trobar .memoria-salada (o projectes/).
if [ -z "${VEA_WORK:-}" ]; then
  _d="$PWD"
  while [ "$_d" != "/" ]; do
    if [ -f "$_d/.memoria-salada" ] || [ -d "$_d/projectes" ]; then VEA_WORK="$_d"; break; fi
    _d="$(dirname "$_d")"
  done
  unset _d
fi
export VEA_WORK="${VEA_WORK:-$PWD}"

# Eines: primer les de VEA_DATA; si no hi són, les antigues dins el repositori (tools/venv, tools/bin).
if [ -x "$VEA_DATA/venv/bin/python" ] || [ ! -x "$VEA_PLUGIN/tools/venv/bin/python" ]; then
  export VEA_TOOLS="$VEA_DATA"
else
  export VEA_TOOLS="$VEA_PLUGIN/tools"
fi
export PATH="$VEA_TOOLS/bin:$PATH"
export VEA_PY="$VEA_TOOLS/venv/bin/python"
# Model Whisper local (sense xarxa)
export HF_HOME="$VEA_TOOLS/models/hf"
export HF_HUB_OFFLINE=1

# DaVinci Resolve scripting API (mateixos valors que el servidor MCP)
export RESOLVE_SCRIPT_API="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting"
export RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
export RESOLVE_MCP="${RESOLVE_MCP:-$HOME/mcp/davinci-resolve-mcp}"
export RESOLVE_PY="$RESOLVE_MCP/venv/bin/python"

# Disc extern de material. Per defecte "Extreme SSD"; es canvia a la configuració del plugin
# (/plugin configure memoria-salada@gurugu) o, només en aquesta màquina, a tools/disc.local (antic).
if [ -z "${VEA_SSD:-}" ] && [ -f "$VEA_PLUGIN/tools/disc.local" ]; then VEA_SSD="$(head -n1 "$VEA_PLUGIN/tools/disc.local")"; fi
export VEA_SSD="${VEA_SSD:-/Volumes/Extreme SSD}"
# Dades amb llicència (no són al plugin). Buides = es fan servir les còpies antigues de plantilles/, si n'hi ha.
export VEA_MUSICA="${VEA_MUSICA:-}"
export VEA_FONTS="${VEA_FONTS:-}"
