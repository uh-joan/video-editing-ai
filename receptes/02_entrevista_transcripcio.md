# R2 · Entrevista: transcripció i índex temàtic

**Objectiu:** tenir tota l'entrevista per escrit amb timecodes i un índex dels temes, perquè el guió (R4) es pugui fer llegint en lloc de mirar 33 minuts de vídeo.

**Skill:** `/transcripcio` · **Script:** `"$VEA_PLUGIN"/tools/scripts/transcriu.py` · **Temps:** ~4–5 min per a 33 min d'entrevista (Whisper large-v3-turbo amb MLX)

## Entrada
- La càmera de l'entrevista que té la pista de veu bona (`01_inventari/audio_pistes.tsv`, columna `recomanada`).
- Vocabulari propi del capítol (noms, àlies, termes de l'ofici), que fa millorar molt la transcripció.

## Pas 1 · Transcripció (script)
```bash
source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"
"$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/transcriu.py <clip_entrevista> --out projectes/<cap>/02_entrevista \
  --prompt "<termes de l'ofici>. <Àlies>, <Nom complet>."
```
Si no se li indica `--pista`, fa servir la pista recomanada per l'inventari.

**Sortides:** `entrevista.json` (paraules amb temps), `.txt` (una línia per segment), `.srt`, `entrevista_paragrafs.md` (paràgrafs separats per pauses de més de 2,5 s, que solen ser canvis de pregunta).

## Pas 2 · Índex temàtic (Claude, seguint la skill)
Claude llegeix `entrevista_paragrafs.md` i escriu `index_tematic.md` amb:
1. **Prèvia:** on acaba (les instruccions de l'entrevistador i les proves no s'usen).
2. **Preguntes:** on parla l'entrevistador (no s'usa mai).
3. **Blocs temàtics** amb timecodes, classificats segons l'estructura de la bíblia (§2): ofici, comunitat i memòria, tècnica d'avui, reflexió.
4. **Frases-titular candidates:** frases curtes i rodones que poden obrir o tancar un bloc, amb timecode.
5. **Humor i anècdotes:** amb la durada (les llargues i autònomes es marquen "per a una altra peça").
6. **Descartables segons la bíblia** (§3): autopresentació, actualitat i política del sector, digressions.
7. **Correccions de transcripció** evidents (dialecte, noms), sense tocar els temps.

## Validació (Rossegall)
- ✔ Transcripció de 33 min, coherent amb la primera passada (alineació de 0,9–1,0 amb el muntatge final).
- ✔ **Índex temàtic a cegues** (un subagent seguint la skill, sense veure el muntatge): 28 blocs. El **97 % de la veu que va fer servir l'editor** surt de blocs marcats `alt`, i res de blocs `baix` o descartables. Les 5 millors frases-titular proposades obren i tanquen els blocs del muntatge real. Els blocs `alt` sumen ~11 min i l'editor en va fer servir ~6 (5:51): la tria fina és feina de R4.
- Les ambigüitats que va trobar la prova són a la skill (secció "Criteris").

## Límits
- El parlar de l'Ebre fa equivocar Whisper ("Muniaio" per *mon iaio*, "la ràpida" per *la Ràpita*). Els temps són fiables; el text cal revisar-lo si va a subtítols.
- No distingeix qui parla: les preguntes de l'entrevistador s'identifiquen pel context.
