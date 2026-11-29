# Pla · Convertir video_edit_AI en un plugin de Claude Code

*29/11/2026 · branca `feat/plugin` · estat: **aprovat (29/11), en construcció***

## 1. Objectiu

Avui el sistema només funciona si obres Claude Code **dins aquesta carpeta**: les skills són a `.claude/skills/`, les regles a `CLAUDE.md` i els scripts escriuen els capítols dins el mateix repositori.

Amb un plugin:
- s'instal·la amb dues ordres a qualsevol ordinador (el del Dani, un portàtil nou);
- les skills funcionen des de qualsevol carpeta de treball (`/memoria-salada:capitol`, `/memoria-salada:guio`…);
- les actualitzacions arriben amb `claude plugin update`, sense tocar les dades dels capítols.

Referència: documentació oficial de plugins (`code.claude.com/docs/en/plugins/overview`, `plugins-reference`, `plugin-marketplaces`).

## 2. El que diu la documentació i ens condiciona

| Fet | Conseqüència per a nosaltres |
|---|---|
| Un plugin instal·lat es **copia** a `~/.claude/plugins/cache/<mercat>/<plugin>/<versió>/` i es canvia a cada actualització | No s'hi pot desar res: ni capítols, ni venv, ni `musica_usada.json` |
| `${CLAUDE_PLUGIN_DATA}` = `~/.claude/plugins/data/<id>/`, es conserva entre versions i s'esborra en desinstal·lar | Hi van el venv, ffmpeg i el model Whisper (~2,8 GB) |
| Les variables `${CLAUDE_PLUGIN_ROOT}` i `${CLAUDE_PLUGIN_DATA}` **no existeixen a la Bash**; només se substitueixen dins el text de les skills, hooks i `.mcp.json` | Cada ordre de cada SKILL.md ha d'escriure la ruta sencera, p. ex. `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"` |
| Un `CLAUDE.md` dins el plugin **no es carrega** | Les 8 regles van a un hook `SessionStart` (`additionalContext`) i a les skills que les necessiten |
| No hi ha suport per a Python/venv; la recomanació és instal·lar-lo des d'un hook a `${CLAUDE_PLUGIN_DATA}` | El venv el crea `/entorn`, **després de demanar permís** (regla 4). El hook només comprova i avisa: mai baixa res |
| `userConfig` demana valors en instal·lar; té tipus `directory` i `file` | Hi demanem el disc del material, la música i les fonts de la sèrie |
| Rutes dels components: han de començar per `./` i no poden sortir del plugin (`..` es rebutja) | Res de `../` ni enllaços simbòlics cap a fora |
| Un `bin/` a l'arrel s'afegeix al PATH, però Cowork no instal·la plugins que en tinguin | No fem servir `bin/`; ffmpeg va a `${CLAUDE_PLUGIN_DATA}/bin` |
| Nom: kebab-case; prohibit començar per `claude-`, `anthropic-`, `cc-plugin-` | Proposta: **`memoria-salada`** |

## 3. Estructura nova

```
video-editing-ai/                    (el repositori = mercat + plugin)
  .claude-plugin/
    plugin.json                      nom, versió, descripció, userConfig
    marketplace.json                 mercat "gurugu" amb un sol plugin, source "./"
  skills/                            ← abans .claude/skills/
    capitol/ entorn/ inventari/ transcripcio/ cataleg/ guio/ muntatge/ referencia/
  hooks/
    hooks.json                       SessionStart → tools/hooks/inici.sh
  receptes/  format/  docs/          sense canvis (només rutes)
  plantilles/                        només lectura: LUTs base, cortines, plantilla de fitxa
  tools/
    env.sh                           separa VEA_PLUGIN (codi) i VEA_WORK (dades)
    check_env.sh
    instal·la.sh                     nou: crea venv, ffmpeg i model a VEA_DATA (amb permís)
    hooks/inici.sh                   nou: regles + estat ràpid de l'entorn
    regles.md                        nou: les 8 regles (font única)
    scripts/*.py
  CLAUDE.md                          es queda, però curt: per a qui desenvolupa el plugin
  README.md                          + secció "Instal·lar el plugin"
```

## 4. On va cada cosa

Tres llocs, tres variables (definides a `tools/env.sh`):

| Variable | Què és | Ruta | Hi va |
|---|---|---|---|
| `VEA_PLUGIN` | Codi, només lectura | `${CLAUDE_PLUGIN_ROOT}` (o el repo amb `--plugin-dir`) | scripts, receptes, format, plantilles base |
| `VEA_DATA` | Eines de la màquina | `${CLAUDE_PLUGIN_DATA}` | `venv/`, `bin/` (ffmpeg, ffprobe), `models/hf/` |
| `VEA_WORK` | Carpeta de treball de la sèrie | la carpeta on s'obre Claude Code (p. ex. `~/MemoriaSalada`) | `projectes/<cap>/`, `estat/musica_usada.json`, `estat/musica_instrumental.json`, `estat/grafisme.json`, `luts/` apreses |

Les dades amb llicència (música, fonts) **no** són al plugin: el plugin en guarda la ruta a `userConfig`.

### Scripts que s'han de tocar

| Script | Avui | Canvi |
|---|---|---|
| `nou_capitol.py` | `ROOT = parents[2]`, crea `ROOT/projectes/` | plantilla de `VEA_PLUGIN`, capítol a `VEA_WORK/projectes/` |
| `audio.py` | llegeix i **escriu** `plantilles/musica_*.json`; música a `plantilles/musica` o `~/Desktop/Tot/...` | estat a `VEA_WORK/estat/`; música de `VEA_MUSICA` (userConfig) |
| `grafisme.py` | **escriu** `plantilles/grafisme.json`; fonts de `plantilles/fonts` | json a `VEA_WORK/estat/`; fonts de `VEA_FONTS` (userConfig) |
| `inventari.py`, `fulls_cataleg.py` | font a `plantilles/fonts/Acumin Pro` | `VEA_FONTS` |
| `aprendre_look.py` | `--out plantilles/luts` | `--out "$VEA_WORK/luts"` |
| `munta_resolve.py`, `render_qc.py` | LUTs de `plantilles/luts` | primer `VEA_WORK/luts`, si no `VEA_PLUGIN/plantilles/luts` |
| tots | `ROOT = VEA_ROOT o parents[2]` | una funció comuna `tools/scripts/rutes.py` amb les tres rutes |

Els scripts es criden amb ruta absoluta (`"$VEA_PLUGIN/tools/scripts/x.py"`) i els capítols amb `--cap "$VEA_WORK/projectes/<cap>"`.

## 5. Configuració (`userConfig` a `plugin.json`)

| Clau | Tipus | Per defecte | Per a què |
|---|---|---|---|
| `disc_material` | `directory` | `/Volumes/Extreme SSD` | substitueix `tools/disc.local` |
| `carpeta_musica` | `directory` | — | biblioteca de música de la sèrie (amb llicència) |
| `carpeta_fonts` | `directory` | — | Acumin Pro i les altres fonts de la sèrie |
| `resolve_mcp` | `directory` | `~/mcp/davinci-resolve-mcp` | servidor MCP i el seu Python |

A les skills es fan servir com `${user_config.disc_material}`; als hooks arriben com `CLAUDE_PLUGIN_OPTION_DISC_MATERIAL`. Es poden canviar amb `/plugin configure memoria-salada@gurugu`.

## 6. Les regles (abans `CLAUDE.md`)

- `tools/regles.md` conté les 8 regles, tal com són ara.
- `hooks/hooks.json` → `SessionStart` (matchers `startup|resume|clear|compact`) executa `tools/hooks/inici.sh`, que:
  1. imprimeix `regles.md` com a `additionalContext` (menys de 10.000 caràcters);
  2. afegeix una línia d'estat ràpid: venv sí/no, disc connectat sí/no, Resolve obert sí/no. Sense xarxa, sense baixar res, en menys d'1 s.
- Cada SKILL.md que toca Resolve o el material repeteix les regles que li afecten (1, 2, 3, 6, 7).

**Atenció:** un hook de plugin s'executa a **totes** les sessions mentre el plugin estigui activat, també fora de la sèrie. Per això `inici.sh` només injecta les regles si la carpeta de treball té `projectes/` o un fitxer `.memoria-salada`; si no, diu una sola línia ("plugin Memòria salada disponible: /memoria-salada:capitol").

## 7. Entorn (`/entorn`)

- `check_env.sh` mira `VEA_DATA` en lloc de `tools/`.
- Si falta alguna cosa, `/entorn` explica què baixarà, d'on i quina mida (ffmpeg ~124 MB, venv ~1,1 GB, model ~1,5 GB), **demana permís** i executa `tools/instal·la.sh`.
- Si la carpeta de treball no té `projectes/`, `/entorn` la prepara (`projectes/`, `estat/`, `luts/`, `.memoria-salada`).
- Opcional: `.mcp.json` amb el servidor de Resolve (`${user_config.resolve_mcp}/venv/bin/python`). Cal confirmar com l'arrenca avui la sessió de DaVinci abans d'afegir-lo.

## 8. Mercat i instal·lació

`.claude-plugin/marketplace.json`:
```json
{
  "name": "gurugu",
  "description": "Eines de la productora gurugú",
  "owner": { "name": "uh-joan" },
  "plugins": [
    { "name": "memoria-salada", "source": "./", "description": "Primer muntatge de capítols de Memòria salada a DaVinci Resolve" }
  ]
}
```

Instal·lació (per al README):
```bash
claude plugin marketplace add uh-joan/video-editing-ai
claude plugin install memoria-salada@gurugu
```

Versions: `version` a `plugin.json` i pujar-la a cada publicació (si no, els usuaris es queden amb la còpia antiga).

## 9. Passos

1. Moure `.claude/skills/*` → `skills/*` (`git mv`, sense esborrar res més).
2. `plugin.json`, `marketplace.json`.
3. `tools/scripts/rutes.py` + `env.sh` amb `VEA_PLUGIN` / `VEA_DATA` / `VEA_WORK`; adaptar els scripts de la taula del §4.
4. Reescriure les ordres de les 8 SKILL.md i de `receptes/*.md` amb `${CLAUDE_PLUGIN_ROOT}` i `$VEA_WORK`.
5. `tools/regles.md`, `hooks/hooks.json`, `tools/hooks/inici.sh`.
6. `check_env.sh` + `instal·la.sh` + `/entorn` nou.
7. README (instal·lació) i `CLAUDE.md` curt per a desenvolupadors.
8. Proves (§10).

## 10. Com ho provarem

1. `claude plugin validate . --strict` sense errors ni avisos.
2. `claude --plugin-dir .` des d'una carpeta de treball buida: surten les 8 skills `memoria-salada:*` i el hook injecta les regles.
3. `/memoria-salada:entorn` en una màquina neta (o amb `CLAUDE_CODE_PLUGIN_CACHE_DIR` temporal): demana permís, instal·la a `VEA_DATA`, tot en verd.
4. Instal·lació real des del mercat local (`claude plugin marketplace add ./`) i comprovar que **res** s'escriu dins la carpeta de la cache.
5. Refer un pas curt de Pepita 2 (inventari + `nou_capitol`) amb el disc connectat, i comparar la sortida amb la d'abans.
6. Comprovar que les regles 1 i 2 continuen actives: `munta_resolve.py` rebutja un projecte que no sigui `_AI`.

## 11. Decisions (aprovades per l'usuari, 29/11)

- **Nom:** plugin `memoria-salada`, mercat `gurugu`.
- **Carpeta de treball per defecte:** `~/MemoriaSalada`. Els capítols que són a l'altre portàtil (`projectes/`) s'hi copien a mà.
- **Repositori públic:** sí. Les dades amb llicència continuen fora.
- **Servidor MCP de Resolve:** dins el plugin (`.mcp.json`), arrencat per `tools/resolve_mcp.sh` amb la ruta de `userConfig`.

## 12. No confirmat a la documentació

- Si la carpeta de la cache és realment de només lectura (la tractarem com si ho fos).
- Com es veu el selector de carpetes dels camps `directory` de `userConfig`.
- Si un enllaç relatiu dins una SKILL.md pot arribar fora de la carpeta de la skill (farem servir sempre `${CLAUDE_PLUGIN_ROOT}`).
