# R9 · So, render i control de qualitat

**Scripts:** `"$VEA_PLUGIN"/tools/scripts/audio.py` (abans de muntar) · `"$VEA_PLUGIN"/tools/scripts/render_qc.py` (després) · `"$VEA_PLUGIN"/tools/scripts/compara_render.py` (validació opcional contra una referència)

## R9a · Àudio (abans de muntar)
```bash
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/audio.py veu    --cap projectes/<cap>
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/audio.py musica --cap projectes/<cap> [--pista "<.wav>"]
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/audio.py instrumental      # un cop: quines pistes de la llibreria no tenen veu
```
- **Veu (`veu.wav`):** la pista recomanada pel inventari, **sencera** (així els temps del guió hi valen), amb filtre de greus a 80 Hz, compressió 3:1, guany perquè els fragments triats quedin a −18 LUFS i limitador a −2,5 dBFS.
- **Música (`musica.wav`):** una pista instrumental de la llibreria (tria automàtica: la primera instrumental que no s'hagi fet servir en un altre capítol; registre a `estat/musica_usada.json` (carpeta de treball)).
  - Si és curta, s'allarga amb una fosa encreuada de 4 s; mai sonen dues passades alhora.
  - **Envolupant:** 0 dB sola, −22 dB de llit sota la veu (trams de veu separats menys de 3 s compten com un de sol), rampes d'1,5 s i fosa final de 32 fotogrames. L'obert queda a −18 LUFS.
- **Llibreria (29/11):** les 12 pistes són instrumentals. Whisper "al·lucina" frases com "Thank you." sobre música, i per això només es compten els segments amb confiança alta.

## R9b · Render i QC (després de muntar)
```bash
PYTHONPATH="$RESOLVE_SCRIPT_API/Modules" "$RESOLVE_PY" "$VEA_PLUGIN"/tools/scripts/render_qc.py --cap projectes/<cap> --projecte "<Nom>"
```
1. Desa el projecte i renderitza: **màster** QuickTime H.264 1080p25 ~20 Mb/s amb LPCM 24/48 (`08_render/<nom>_master.mov`).
2. **Versió web** amb ffmpeg: H.264 (CRF 18) + AAC 320k, loudnorm a −14 LUFS / −1,5 dBTP (`_web.mp4`).
3. **QC (`08_render/qc.md`)**, amb la llista de la bíblia §10:
   - grade a cada clip de càmera;
   - cap clip d'1 fotograma;
   - fonts a 25 fps;
   - cap media a l'Escriptori;
   - zoom ≤ 200 %;
   - música en una sola peça;
   - durada de 5–6 min;
   - durada del màster igual a la timeline;
   - web a −14 LUFS i ≤ −1 dBTP;
   - màster ≤ −1 dBTP;
   - sense negres ni imatge congelada (fora de la cartela);
   - **cap moviment de càmera greu** (`moviment.py --master`, feedback de Pepita 2): reenquadraments o cops a l'entrevista i sacsejades als inserts; els lleus es llisten per revisar-los;
   - **cap fotograma negre solt**: la lluminositat de cada fotograma es revisa, perquè un forat d'1–3 fotogrames entre clips no el veu `blackdetect`.
4. **Revisió visual obligatòria** amb fulls de contacte de tot el màster. El QC automàtic no veu un pla desenfocat, una càmera tapada o una pell cremada.

## Validació (Rossegall_AI, 29/11)
- Render en 32 s; durada 5:16,7.
- QC: tot en ✔ menys el true peak del màster (−0,3 dBTP), corregit per als capítols següents baixant el limitador de la veu.
- Web: −14,1 LUFS, −1,3 dBTP.
- `compara_render.py`: mateix fotograma de font que l'original → **ΔE 2,4–3,2 a l'entrevista**.
