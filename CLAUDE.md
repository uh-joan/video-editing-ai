# video_edit_AI · instruccions per a Claude

Aquest projecte produeix capítols de la sèrie documental *Memòria salada* (productora gurugú, Terres de l'Ebre): del material en brut (entrevista + recursos) fins a un primer muntatge a DaVinci Resolve, renderitzat i amb control de qualitat, que després remata l'editor.

**Llegeix `README.md` sencer abans de fer res.** És la guia d'ús: carpetes, skills, receptes, scripts i com acompanyar un usuari nou (el Dani) des de zero.

## Regles que no es poden saltar
1. **DaVinci Resolve: els projectes existents són només lectura** (Rosegall, ReelRossegall, Pepita, Agusti, Palmeros, Origens, RecordGuinesJota i qualsevol altre que no hagi creat aquesta eina). Es poden obrir per llegir-los, però mai desar-los, canviar-los de pàgina ni tocar-ne les timelines. Tot el que s'escriu va a **projectes nous** (per defecte amb el sufix `_AI`); `munta_resolve.py` ja ho comprova: no ho saltis.
2. **El material en brut no es toca:** ni a l'SSD (`/Volumes/Extreme SSD`) ni a `material/`. No es mou, no es renomena, no es converteix i no s'esborra.
3. **No s'esborra res** sense que l'usuari ho demani explícitament (timelines antigues, renders, projectes de prova).
4. **Descàrregues:** abans de baixar res (programes, models, paquets), demana permís dient què, d'on i quina mida.
5. **Punt de control humà:** el guió (`04_guio/guio.md`) l'aprova l'usuari abans de muntar, tret que digui "fes-ho tot sense parar".
6. **Revisió visual obligatòria** després de cada render: fulls de contacte de tot el màster i tires dels trams que marqui el QC. El QC automàtic no ho veu tot.
7. **Res de plans repetits ni moviments de càmera** (feedback de l'usuari): cap presa dues vegades, cap parell d'inserts que s'assemblin (la mateixa casa, la mateixa barca), cap reenquadrament ni cop de càmera a pantalla. `guio.py` i `render_qc.py` ho comproven; no ho saltis.
8. Tot en **català**, amb paraules planeres: l'usuari no és tècnic.

## Com treballar
- El material normalment es llegeix **directament d'un disc dur extern** (`/Volumes/<disc>/…`), sense copiar-lo: README §4b. El disc ha d'estar connectat per a l'inventari, la transcripció, el catàleg, el moviment, el muntatge i el render.
- Abans de qualsevol recepta: skill `/entorn` (o `tools/check_env.sh`). A cada ordre: `source tools/env.sh` i `"$VEA_PY" -I` per als scripts.
- Capítol sencer: skill `/capitol`. Cada pas té la seva skill (`/inventari`, `/transcripcio`, `/cataleg`, `/guio`, `/muntatge`, `/referencia`).
- Cada capítol té una fitxa viva, `projectes/<cap>/CAPITOL.md`: llegeix-la en reprendre'l i actualitza-la en acabar cada pas.
- Quan l'usuari dóna feedback, a més de corregir el capítol, **millora l'eina o la recepta** perquè no torni a passar, i apunta-ho a la fitxa i a la recepta.
