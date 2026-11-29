#!/bin/bash
# Arrenca el servidor MCP de DaVinci Resolve (davinci-resolve-mcp) per al plugin (.mcp.json).
# Ús: resolve_mcp.sh <carpeta del servidor>   (ve de la configuració del plugin: "Servidor MCP de DaVinci Resolve")
dir="${1:-$HOME/mcp/davinci-resolve-mcp}"
case "$dir" in "~") dir="$HOME" ;; "~/"*) dir="$HOME/${dir#\~/}" ;; esac
py="$dir/venv/bin/python"
if [ ! -x "$py" ]; then
  echo "memoria-salada: no trobo el servidor MCP de Resolve a $dir (falta venv/bin/python). Configura'l amb /plugin configure memoria-salada@gurugu o mira /memoria-salada:entorn." >&2
  exit 1
fi
entrada=""
for c in src/main.py resolve_mcp_server.py src/resolve_mcp_server.py main.py; do
  if [ -f "$dir/$c" ]; then entrada="$dir/$c"; break; fi
done
if [ -z "$entrada" ]; then
  echo "memoria-salada: no trobo el punt d'entrada del servidor MCP a $dir (src/main.py o resolve_mcp_server.py)." >&2
  exit 1
fi
export RESOLVE_SCRIPT_API="/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting"
export RESOLVE_SCRIPT_LIB="/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so"
export PYTHONPATH="$RESOLVE_SCRIPT_API/Modules${PYTHONPATH:+:$PYTHONPATH}"
cd "$dir" && exec "$py" "$entrada"
