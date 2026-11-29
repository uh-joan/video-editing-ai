# Entorn de video_edit_AI. Ús:  source tools/env.sh
VEA_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)"
export VEA_ROOT
export VEA_TOOLS="$VEA_ROOT/tools"
export PATH="$VEA_TOOLS/bin:$PATH"
export VEA_PY="$VEA_TOOLS/venv/bin/python"
# Model Whisper local (sense xarxa)
export HF_HOME="$VEA_TOOLS/models/hf"
export HF_HUB_OFFLINE=1
# DaVinci Resolve scripting API (mateixos valors que el servidor MCP)
export RESOLVE_SCRIPT_API="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting"
export RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
export RESOLVE_MCP="$HOME/mcp/davinci-resolve-mcp"
export RESOLVE_PY="$RESOLVE_MCP/venv/bin/python"
# Disc extern de material (on hi ha l'entrevista, els recursos i l'arxiu Orígens).
# Per defecte "Extreme SSD". Per fer servir un altre disc: export VEA_SSD="/Volumes/<nom del disc>" abans de "source tools/env.sh",
# o escriu la ruta a tools/disc.local (una sola línia; aquest fitxer és només d'aquesta màquina).
if [ -z "${VEA_SSD:-}" ] && [ -f "$VEA_TOOLS/disc.local" ]; then VEA_SSD="$(head -n1 "$VEA_TOOLS/disc.local")"; fi
export VEA_SSD="${VEA_SSD:-/Volumes/Extreme SSD}"
