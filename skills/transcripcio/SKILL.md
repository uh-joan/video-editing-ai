---
name: transcripcio
description: Recepta R2 de Memòria salada. Transcriu l'entrevista amb Whisper local i en fa l'índex temàtic (blocs, frases-titular, humor, anècdotes, descartables). Fes-la servir després de l'inventari i abans del guió.
---

# R2 · Transcripció i índex temàtic de l'entrevista

> **Rutes del plugin.** El plugin és a `${CLAUDE_PLUGIN_ROOT}`. Cada ordre de Bash comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`, que defineix `$VEA_PLUGIN` (el codi), `$VEA_PY` (el Python), `$VEA_WORK` (la carpeta de treball, la que té `projectes/`) i `$VEA_SSD` (el disc del material). Les ordres s'executen des de la carpeta de treball, i `projectes/<cap>` és relatiu a ella.

Recepta completa: `${CLAUDE_PLUGIN_ROOT}/receptes/02_entrevista_transcripcio.md`. Regles: `${CLAUDE_PLUGIN_ROOT}/format/MEMORIA_SALADA.md` (§2 estructura, §3 discurs).

## Pas 1 · Transcriure
1. Mira `projectes/<cap>/01_inventari/audio_pistes.tsv`: el clip amb `recomanada = SÍ` és el que es transcriu.
2. Prepara un `--prompt` amb el vocabulari del capítol: el nom i l'àlies de l'entrevistat, els termes de l'ofici i els llocs. Pregunta'ls a l'usuari si no els saps.
3. Executa-ho en segon pla (triga ~5 min per a 30 min d'entrevista):
   ```bash
   source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"
   "$VEA_PY" -I "$VEA_PLUGIN"/tools/scripts/transcriu.py <ruta del clip> --out projectes/<cap>/02_entrevista --prompt "<vocabulari>"
   ```

## Pas 2 · Índex temàtic
Llegeix `02_entrevista/entrevista_paragrafs.md` sencer i escriu `02_entrevista/index_tematic.md` amb aquestes seccions, sempre amb els timecodes **hh:mm:ss de l'entrevista**:

1. **Resum** (3–4 línies): qui és, de què parla, el to.
2. **Prèvia:** de quin a quin moment, i on comença l'entrevista de debò.
3. **Intervencions de l'entrevistador** (preguntes): una llista de timecodes. No s'usen mai al muntatge.
4. **Blocs temàtics:** una taula `inici | fi | bloc de la bíblia (ofici / comunitat-memòria / tècnica-avui / reflexió / fora-de-fil) | tema concret | valor (alt/mitjà/baix)`.
5. **Frases-titular candidates:** la frase literal + timecode + per a què serviria (obrir el capítol, tancar un bloc, frase final).
6. **Humor:** frase + timecode.
7. **Anècdotes:** timecode d'inici i fi, durada i un resum. Marca "per a una altra peça" les que són llargues (>60 s) i autònomes.
8. **Descartables segons la bíblia:** autopresentació (el rètol ja ho diu), actualitat i política del sector, digressions, temes massa personals, amb el motiu.
9. **Correccions de transcripció:** paraules mal transcrites que es repeteixen ("Muniaio" → *mon iaio*).
10. **Temes per als inserts:** els temes del vocabulari comú de R3 (`${CLAUDE_PLUGIN_ROOT}/receptes/03_recursos_cataleg.md`) que surten a cada bloc, per creuar-los amb el catàleg.

## Criteris (aclariments de la primera prova)
- **Mida dels blocs:** cada bloc és un **tema concret de 20–90 s**. Una entrevista de 30 min en dona uns 20–30. Les categories grans de la bíblia (ofici, comunitat-memòria, tècnica-avui, reflexió) van a la columna "bloc de la bíblia".
- **Categoria `fora-de-fil`:** és vàlida a la taula de blocs (valor `baix`), i el tram es repeteix a la secció 8 amb el motiu.
- **Valor:** `alt` / `alt (humor)` / `mitjà` / `baix`. Afegeix `(sensible)` quan una frase és potent però toca un tema personal delicat: no la descartis, que ho decideixi l'usuari a R4.
- **Anècdotes:** les llargues (>60 s) però **dins el fil** es queden al capítol, marcades "per retallar". Només les llargues i **autònomes** (s'entenen soles i no són de la tradició) són "per a una altra peça".
- **Tècnica antiga molt detallada** (materials, mides, peces): bloc `ofici`, valor `baix (dades fines)`.
- **Qui parla:** si no està clar si és l'entrevistador, posa ❓ al costat del timecode a la secció 3.
- **Frases literals:** copia-les tal com estan a la transcripció i, si hi ha errors, afegeix la versió corregida entre claudàtors: "tolopeix [tot lo peix]".
- **Correccions:** proposa el terme correcte només si n'estàs segur; si no, marca'l amb ❓. Si existeix `projectes/<cap>/glossari.md`, fes-lo servir i amplia'l amb els termes nous.
- **Secció 10:** només per als blocs amb valor `alt` o `mitjà`.
- **Prèvia amb contingut** (segona prova, Pepita): si abans de començar l'entrevista l'entrevistat ja diu coses bones (una anècdota, humor), indexa-les com un bloc normal i marca'n el tram com a "prèvia (utilitzable)". Mai les preguntes ni les instruccions.
- **Forats de Whisper:** si hi ha trams de més de 10 s sense text quan l'entrevistat parla (`transcriu.py` els llista a l'inici de `entrevista_paragrafs.md`), indica-ho a la secció 9. No els pots fer servir al guió fins que no es retranscriguin.
- **Noms:** la secció 1 ha d'incloure el nom complet tal com el diu l'entrevistat i qualsevol malnom o àlies. Si no coincideix amb el que diu la producció (plantilles, notes), avisa-ho.

## Regles
- No resumeixis amb paraules teves dins les frases: les frases candidates es copien literalment.
- Sigues exhaustiu en els timecodes: el guió (R4) en dependrà.
- Per a qualsevol script, fes servir `$VEA_PY` (de `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"`): el `python3` del sistema no funciona en aquest Mac.

## Validació (Rossegall, 29/11)
A la prova a cegues, el 97 % de la veu que va fer servir l'editor sortia de blocs `alt`, i les 5 millors frases-titular eren les que obren i tanquen els blocs del muntatge real.
