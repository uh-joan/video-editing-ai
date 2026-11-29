# video-editing-ai · notes per desenvolupar el plugin

Aquest repositori és el **plugin de Claude Code `memoria-salada`** i el seu mercat (`gurugu`). Fa el primer muntatge de capítols de la sèrie *Memòria salada* a DaVinci Resolve. La guia d'ús és `README.md`; com es va convertir en plugin, `docs/PLA_PLUGIN.md`.

Aquest fitxer només es carrega quan s'obre Claude Code **dins el repositori** (un CLAUDE.md dins un plugin no es carrega mai). Per als usuaris, les regles són a `tools/regles.md` i les injecta el hook `SessionStart` (`hooks/hooks.json` → `tools/hooks/inici.sh`).

## Regles
- Les 8 regles de `tools/regles.md` valen també aquí. Llegeix-les abans de tocar res que parli amb Resolve o amb el material.
- Tot en **català** planer: els usuaris no són tècnics.
- **El plugin és només lectura en ús:** cap script pot escriure dins `$VEA_PLUGIN`. Els capítols i l'estat van a la carpeta de treball (`$VEA_WORK`), les eines a `$VEA_DATA`. Fes servir `tools/scripts/rutes.py` (`rutes.WORK`, `rutes.estat(...)`, `rutes.luts()`, `rutes.FONTS`, `rutes.MUSICA`).
- A les SKILL.md, les rutes del plugin s'escriuen `${CLAUDE_PLUGIN_ROOT}/…` (Claude Code les substitueix). A la Bash aquesta variable no existeix: cada ordre comença amb `source "${CLAUDE_PLUGIN_ROOT}/tools/env.sh"` i després fa servir `$VEA_PLUGIN`.
- Res de dades amb llicència ni personals al repositori (és públic): vegeu `.gitignore`.

## Provar
```bash
claude plugin validate .
```
```bash
claude --plugin-dir ~/code/video-editing-ai
```
El segon, des d'una carpeta de treball (p. ex. `~/MemoriaSalada`). `/reload-plugins` recarrega els canvis. Abans de publicar, puja `version` a `.claude-plugin/plugin.json`.
