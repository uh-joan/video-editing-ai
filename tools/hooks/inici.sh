#!/bin/bash
# Hook SessionStart del plugin memoria-salada (hooks/hooks.json).
# 1. Desa la configuració del plugin a $CLAUDE_PLUGIN_DATA/config.sh, perquè tools/env.sh la trobi des de la Bash
#    (les variables CLAUDE_PLUGIN_* només arriben als hooks, no a les ordres de la Bash).
# 2. Si la carpeta de la sessió és una carpeta de treball de la sèrie, posa les regles i l'estat ràpid de l'entorn
#    al context de Claude (el text que surt per stdout). Si no, només una línia.
# No baixa res, no fa servir la xarxa i acaba en menys d'1 s.
cat >/dev/null 2>&1   # l'entrada JSON del hook no cal

PLUGIN="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/../.." && pwd)}"
DATA="${CLAUDE_PLUGIN_DATA:-$HOME/.claude/plugins/data/memoria-salada-gurugu}"
WORK="${CLAUDE_PROJECT_DIR:-$PWD}"

expand() { case "$1" in "~") printf %s "$HOME" ;; "~/"*) printf %s "$HOME/${1#\~/}" ;; *) printf %s "$1" ;; esac; }
esc() { printf %s "$1" | sed 's/[\\"$`]/\\&/g'; }

SSD="$(expand "${CLAUDE_PLUGIN_OPTION_DISC_MATERIAL:-}")"
MUSICA="$(expand "${CLAUDE_PLUGIN_OPTION_CARPETA_MUSICA:-}")"
FONTS="$(expand "${CLAUDE_PLUGIN_OPTION_CARPETA_FONTS:-}")"
MCP="$(expand "${CLAUDE_PLUGIN_OPTION_RESOLVE_MCP:-}")"

mkdir -p "$DATA" 2>/dev/null && {
  echo "# Escrit per tools/hooks/inici.sh a cada sessió. No l'editis: canvia la configuració amb /plugin configure memoria-salada@gurugu."
  printf ': "${VEA_DATA:=%s}"; export VEA_DATA\n' "$(esc "$DATA")"
  [ -n "$SSD" ] && printf ': "${VEA_SSD:=%s}"; export VEA_SSD\n' "$(esc "$SSD")"
  [ -n "$MUSICA" ] && printf ': "${VEA_MUSICA:=%s}"; export VEA_MUSICA\n' "$(esc "$MUSICA")"
  [ -n "$FONTS" ] && printf ': "${VEA_FONTS:=%s}"; export VEA_FONTS\n' "$(esc "$FONTS")"
  [ -n "$MCP" ] && printf ': "${RESOLVE_MCP:=%s}"; export RESOLVE_MCP\n' "$(esc "$MCP")"
  true
} > "$DATA/config.sh.tmp" && mv "$DATA/config.sh.tmp" "$DATA/config.sh"

# Fora d'una carpeta de treball de la sèrie: només una línia.
if [ ! -f "$WORK/.memoria-salada" ] && [ ! -d "$WORK/projectes" ]; then
  echo "Plugin Memòria salada disponible. Per fer un capítol: /memoria-salada:capitol (prepara la carpeta de treball amb /memoria-salada:entorn)."
  exit 0
fi

si() { if eval "$1" >/dev/null 2>&1; then printf "sí"; else printf "no"; fi; }
TOOLS="$DATA"; [ ! -x "$DATA/venv/bin/python" ] && [ -x "$PLUGIN/tools/venv/bin/python" ] && TOOLS="$PLUGIN/tools"
DISC="${SSD:-/Volumes/Extreme SSD}"

cat "$PLUGIN/tools/regles.md"
cat <<EOF

## Rutes d'aquesta sessió
- Plugin (només lectura; és el \`\${CLAUDE_PLUGIN_ROOT}\` de les skills i les receptes): \`$PLUGIN\`
- Carpeta de treball: \`$WORK\`
- Eines d'aquesta màquina: \`$TOOLS\`
- A cada ordre de Bash: \`source "$PLUGIN/tools/env.sh"\`

## Estat ràpid (sense comprovar res a fons: per a això, /memoria-salada:entorn)
- Python i Whisper instal·lats: $(si "[ -x '$TOOLS/venv/bin/python' ] && [ -d '$TOOLS/models/hf' ]")
- ffmpeg: $(si "[ -x '$TOOLS/bin/ffmpeg' ]")
- Disc del material ($DISC) connectat: $(si "[ -d '$DISC' ]")
- DaVinci Resolve obert: $(si "pgrep -qf 'DaVinci Resolve.app/Contents/MacOS/Resolve'")
EOF
exit 0
