#!/bin/bash
# Comprova que l'entorn de video_edit_AI està a punt. Només lectura: no modifica res.
source "$(dirname "$0")/env.sh"
ok=0; ko=0; av=0
pass() { printf "  \033[32m✔\033[0m %s\n" "$1"; ok=$((ok+1)); }
fail() { printf "  \033[31m✘\033[0m %s\n      → %s\n" "$1" "$2"; ko=$((ko+1)); }
warn() { printf "  \033[33m!\033[0m %s\n      → %s\n" "$1" "$2"; av=$((av+1)); }

echo "Eines de mitjans"
for b in ffmpeg ffprobe; do
  if v=$("$VEA_TOOLS/bin/$b" -version 2>/dev/null | head -1 | cut -d' ' -f1-3); then pass "$v"; else fail "$b" "Falta $VEA_TOOLS/bin/$b"; fi
done

echo "Python i transcripció"
if "$VEA_PY" -I -c "import mlx_whisper, PIL, numpy" 2>/dev/null; then pass "venv: mlx-whisper, Pillow, numpy"; else fail "venv de tools" "Recrea'l: ~/.local/bin/uv venv tools/venv && uv pip install mlx-whisper pillow numpy"; fi
if "$VEA_PY" -I -c "from huggingface_hub import snapshot_download as s; s('mlx-community/whisper-large-v3-turbo')" >/dev/null 2>&1; then pass "model whisper-large-v3-turbo (local)"; else fail "model Whisper" "HF_HUB_OFFLINE=0 i torna'l a baixar a tools/models/hf"; fi

echo "DaVinci Resolve"
if [ -d "/Applications/DaVinci Resolve/DaVinci Resolve.app" ]; then pass "Resolve instal·lat"; else fail "Resolve" "No és a /Applications"; fi
if [ -x "$RESOLVE_PY" ]; then pass "servidor MCP a $RESOLVE_MCP"; else fail "servidor MCP" "Falta $RESOLVE_PY"; fi
if pgrep -qf "DaVinci Resolve.app/Contents/MacOS/Resolve"; then
  r=$(PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" -c '
import DaVinciResolveScript as d
r = d.scriptapp("Resolve")
if not r: print("NOCONN")
else:
    pm = r.GetProjectManager()
    print(r.GetProductName(), r.GetVersionString(), "| projecte obert:", pm.GetCurrentProject().GetName())
' 2>/dev/null)
  if [ -z "$r" ] || [ "$r" = "NOCONN" ]; then fail "connexió amb Resolve" "Preferences › General › External scripting using = Local"; else pass "connectat: $r"; fi
else
  warn "Resolve no està obert" "Obre'l abans de les receptes 05–09"
fi

echo "Material i espai"
if [ -d "$VEA_SSD" ]; then pass "disc extern $VEA_SSD connectat ($(df -h "$VEA_SSD" | awk 'NR==2{print $4}') lliures)"
else warn "disc extern $VEA_SSD no connectat" "Connecta'l, o indica'n un altre a tools/disc.local. Discos connectats ara: $(ls /Volumes | grep -v '^Macintosh HD' | tr '\n' ',' | sed 's/,$//')"; fi
pass "disc intern: $(df -h "$HOME" | awk 'NR==2{print $4}') lliures"

echo "Tipografies del grafisme"
fontdirs="/System/Library/Fonts /Library/Fonts $HOME/Library/Fonts"
if find $fontdirs -iname "AmericanTypewriter*" 2>/dev/null | grep -q .; then pass "American Typewriter (slab de la sèrie)"; else fail "American Typewriter" "Font de sistema de macOS: no s'ha trobat"; fi
if [ -f "$VEA_ROOT/plantilles/fonts/README.md" ]; then pass "fonts de la sèrie documentades a plantilles/fonts"; else warn "grotesca del títol" "Pendent de confirmar quina és (vegeu format/MEMORIA_SALADA.md §8)"; fi

echo
printf "Resultat: %d correctes, %d avisos, %d errors\n" "$ok" "$av" "$ko"
[ "$ko" -eq 0 ]
