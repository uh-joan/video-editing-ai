#!/bin/bash
# Comprova que l'entorn del plugin memoria-salada està a punt. Només lectura: no modifica res.
# Les solucions "→ installa.sh <pas>" són de tools/installa.sh (els passos que baixen coses demanen permís abans).
source "$(dirname "$0")/env.sh"
ok=0; ko=0; av=0
pass() { printf "  \033[32m✔\033[0m %s\n" "$1"; ok=$((ok+1)); }
fail() { printf "  \033[31m✘\033[0m %s\n      → %s\n" "$1" "$2"; ko=$((ko+1)); }
warn() { printf "  \033[33m!\033[0m %s\n      → %s\n" "$1" "$2"; av=$((av+1)); }

echo "Eines de mitjans"
for b in ffmpeg ffprobe; do
  v=$("$VEA_TOOLS/bin/$b" -version 2>/dev/null | head -1 | cut -d' ' -f1-3)
  if [ -n "$v" ]; then pass "$v"; else fail "$b" "Falta $VEA_TOOLS/bin/$b → installa.sh ffmpeg"; fi
done

echo "Python i transcripció"
if "$VEA_PY" -I -c "import mlx_whisper, PIL, numpy" 2>/dev/null; then pass "venv: mlx-whisper, Pillow, numpy"; else fail "Python (venv)" "Falta a $VEA_TOOLS/venv → installa.sh venv (~1,1 GB, cal permís)"; fi
if "$VEA_PY" -I -c "from huggingface_hub import snapshot_download as s; s('mlx-community/whisper-large-v3-turbo')" >/dev/null 2>&1; then pass "model whisper-large-v3-turbo (local)"; else fail "model Whisper" "Falta a $HF_HOME → installa.sh model (~1,5 GB, cal permís)"; fi

echo "DaVinci Resolve"
if [ -d "/Applications/DaVinci Resolve/DaVinci Resolve.app" ]; then pass "Resolve instal·lat"; else fail "Resolve" "No és a /Applications"; fi
if [ -x "$RESOLVE_PY" ]; then pass "servidor MCP a $RESOLVE_MCP"; else fail "servidor MCP" "Falta $RESOLVE_PY → configura la carpeta a /plugin configure memoria-salada@gurugu"; fi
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
else warn "disc extern $VEA_SSD no connectat" "Connecta'l, o canvia'l a /plugin configure memoria-salada@gurugu (Disc del material). Discos connectats ara: $(ls /Volumes | grep -v '^Macintosh HD' | tr '\n' ',' | sed 's/,$//')"; fi
pass "disc intern: $(df -h "$HOME" | awk 'NR==2{print $4}') lliures"

echo "Tipografies del grafisme"
fontdirs="/System/Library/Fonts /Library/Fonts $HOME/Library/Fonts"
if find $fontdirs -iname "AmericanTypewriter*" 2>/dev/null | grep -q .; then pass "American Typewriter (slab de la sèrie)"; else fail "American Typewriter" "Font de sistema de macOS: no s'ha trobat"; fi
FONTS_DIR="${VEA_FONTS:-$VEA_PLUGIN/plantilles/fonts}"
if [ -f "$FONTS_DIR/Acumin Pro/AcuminPro-Regular.otf" ]; then pass "Acumin Pro a $FONTS_DIR"; else warn "Acumin Pro (amb llicència) no és a $FONTS_DIR" "Indica la carpeta de fonts a /plugin configure memoria-salada@gurugu (Fonts de la sèrie). Cal per al grafisme i els fulls"; fi

echo "Música i color"
MUS_DIR="${VEA_MUSICA:-}"; [ -z "$MUS_DIR" ] && { [ -d "$VEA_PLUGIN/plantilles/musica" ] && MUS_DIR="$VEA_PLUGIN/plantilles/musica" || MUS_DIR="$HOME/Desktop/Tot/Memòria Salada/06_Musica"; }
if [ -d "$MUS_DIR" ]; then pass "música de la sèrie a $MUS_DIR"; else warn "música de la sèrie no trobada ($MUS_DIR)" "Indica la carpeta a /plugin configure memoria-salada@gurugu (Música de la sèrie). Cal per al muntatge"; fi
LUTDIR="/Library/Application Support/Blackmagic Design/DaVinci Resolve/LUT/VEA"
if ls "$LUTDIR"/VEA_*.cube >/dev/null 2>&1; then pass "LUTs de la sèrie a Resolve"; else warn "LUTs de la sèrie no instal·lades a Resolve" "installa.sh luts (no baixa res)"; fi

echo "Carpeta de treball"
if [ -f "$VEA_WORK/.memoria-salada" ] || [ -d "$VEA_WORK/projectes" ]; then pass "$VEA_WORK ($(ls "$VEA_WORK/projectes" 2>/dev/null | wc -l | tr -d ' ') capítols)"; else warn "$VEA_WORK no és una carpeta de treball de la sèrie" "installa.sh carpeta (o obre Claude Code a la carpeta de la sèrie, p. ex. ~/MemoriaSalada)"; fi

echo
printf "Resultat: %d correctes, %d avisos, %d errors\n" "$ok" "$av" "$ko"
[ "$ko" -eq 0 ]
