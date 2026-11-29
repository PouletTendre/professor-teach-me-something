"""Workflow run_workflow pour produire un cours complet en LaTeX chapitré.

Ce script gère de façon gracieuse les outils optionnels :
- diagram_skill_dir absent -> schémas dessinés directement en TikZ/PGFPlots natif
- humanizer_skill_path absent -> passe de réécriture autonome via references/voice-sample.md
- latex_engine == "none" -> vérification structurelle + génération de BUILD.md (local & Overleaf)
"""

from pathlib import PurePosixPath

REQUIRED_KEYS = (
    "course_dir",
    "skill_dir",
    "chapters",
    "language",
)

missing = [k for k in REQUIRED_KEYS if k not in args]
if missing:
    raise ValueError(f"Clés manquantes dans args : {', '.join(missing)}")

course_dir = str(args["course_dir"]).replace("\\", "/").rstrip("/")
skill_dir = str(args["skill_dir"]).replace("\\", "/").rstrip("/")
chapters = list(args["chapters"])
language = str(args.get("language", "fr"))

raw_diagram = args.get("diagram_skill_dir")
diagram_skill_dir = str(raw_diagram).replace("\\", "/").rstrip("/") if raw_diagram else None

raw_humanizer = args.get("humanizer_skill_path")
humanizer_skill_path = str(raw_humanizer).replace("\\", "/") if raw_humanizer else None

playwright_available = bool(args.get("playwright_available", False))
latex_engine = str(args.get("latex_engine", "auto")).lower()
build_standalone_chapters = bool(args.get("build_standalone_chapters", True))

if not chapters:
    raise ValueError("args['chapters'] doit contenir au moins un chapitre.")

for idx, ch in enumerate(chapters, start=1):
    for key in ("number", "slug", "title"):
        if key not in ch:
            raise ValueError(f"Chapitre #{idx} incomplet, clé manquante : {key}")


CHAPTER_SCHEMA = {
    "type": "object",
    "properties": {
        "chapter_slug": {"type": "string"},
        "tex_path": {"type": "string"},
        "sol_path": {"type": "string"},
        "recap_path": {"type": "string"},
        "diagrams": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "spec_path": {"type": "string"},
                    "html_path": {"type": "string"},
                    "png_path": {"type": "string"},
                    "title": {"type": "string"},
                },
                "required": ["id", "spec_path", "html_path", "png_path", "title"],
            },
        },
    },
    "required": ["chapter_slug", "tex_path", "sol_path", "recap_path", "diagrams"],
}

DIAGRAM_SCHEMA = {
    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "html_path": {"type": "string"},
        "exported_path": {"type": "string"},
        "exported_format": {"type": "string"},
        "notes": {"type": "string"},
    },
    "required": ["id", "html_path", "exported_path", "exported_format", "notes"],
}

STYLE_SCHEMA = {
    "type": "object",
    "properties": {
        "chapter_slug": {"type": "string"},
        "edited_files": {"type": "array", "items": {"type": "string"}},
        "mode": {"type": "string"},
        "summary": {"type": "string"},
    },
    "required": ["chapter_slug", "edited_files", "mode", "summary"],
}

ASSEMBLY_SCHEMA = {
    "type": "object",
    "properties": {
        "main_tex": {"type": "string"},
        "standalone_files": {"type": "array", "items": {"type": "string"}},
        "fixes_applied": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["main_tex", "standalone_files", "fixes_applied"],
}

BUILD_SCHEMA = {
    "type": "object",
    "properties": {
        "engine_used": {"type": "string"},
        "pdf_path": {"type": "string"},
        "standalone_pdfs": {"type": "array", "items": {"type": "string"}},
        "page_count": {"type": "integer"},
        "warnings": {"type": "array", "items": {"type": "string"}},
        "diagram_count": {"type": "integer"},
    },
    "required": ["engine_used", "pdf_path", "standalone_pdfs", "page_count", "warnings", "diagram_count"],
}


def _prior_recap_paths(current_index: int) -> list[str]:
    return [
        f"{course_dir}/recaps/{chapters[i]['slug']}-recap.md"
        for i in range(current_index)
    ]


# ---------------------------------------------------------------------------
# Phase 3a : Rédaction séquentielle des chapitres
# ---------------------------------------------------------------------------
phase("Phase 3a — Rédaction séquentielle des chapitres")
log(
    f"Démarrage de la rédaction séquentielle pour {len(chapters)} chapitre(s) "
    f"(langue={language}, diagram-design={'oui' if diagram_skill_dir else 'non/TikZ'})."
)


async def draft_chapter(item: tuple[int, dict]) -> dict:
    idx, ch = item
    num = ch["number"]
    slug = ch["slug"]
    title = ch["title"]
    prior_recaps = _prior_recap_paths(idx)
    prior_block = (
        "\n".join(f"- `{p}`" for p in prior_recaps)
        if prior_recaps
        else "- (Aucun chapitre précédent : c'est le chapitre d'ouverture.)"
    )

    tex_path = f"{course_dir}/chapters/{slug}.tex"
    sol_path = f"{course_dir}/solutions/{slug}-sol.tex"
    recap_path = f"{course_dir}/recaps/{slug}-recap.md"

    if diagram_skill_dir:
        diagram_block = (
            f"- Pour les schémas : aucun plafond artificiel — créer autant de schémas que nécessaire pour rendre les mécanismes limpides.\n"
            f"- Pour chaque schéma `diagram-design` prévu (`fig01`, `fig02`, ...), insérer dans `{tex_path}` le bloc "
            f"`\\begin{{figure}}[htbp] ... \\includegraphics[width=0.92\\linewidth]{{figures/{slug}-figXX.png}} ... \\end{{figure}}` "
            f"et écrire sa fiche complète dans `{course_dir}/figures/specs/{slug}-figXX.md`.\n"
            f"- Pour les courbes mathématiques pures, utiliser `tikz`/`pgfplots` directement dans `{tex_path}`."
        )
    else:
        diagram_block = (
            "- `diagram-design` n'est pas installé sur cette machine : suivre la section « Mode sans diagram-design (repli TikZ / PGFPlots natif) » de `lesson-pedagogy.md`.\n"
            f"- Dessiner chaque schéma directement dans `{tex_path}` en `tikzpicture` / `pgfplots` sobre avec la palette de `preamble.tex` (`InkColor`, `SlateColor`, `AccentColor`, `LinkColor`, `PaperTint`), sans plafond de nombre mais en gardant 4 à 9 nœuds max par figure.\n"
            "- Retourner `diagrams: []`."
        )

    prompt = f"""Tu rédiges le chapitre {num} (« {title} », slug `{slug}`) du manuel de cours dans `{course_dir}`.
Langue du cours : `{language}`.

## Lectures obligatoires avant d'écrire
1. `{skill_dir}/references/lesson-pedagogy.md`
2. `{skill_dir}/references/latex-style.md`
3. `{skill_dir}/references/syllabus-contract.md` (section récapitulatif)
4. `{course_dir}/MISSION.md`
5. `{course_dir}/RESOURCES.md`
6. `{course_dir}/syllabus.md` (contrat exact de ce chapitre {num})
7. `{course_dir}/GLOSSARY.md`
8. Récaps des chapitres déjà rédigés :
{prior_block}

## Consignes de production
- Respecter strictement le contrat du chapitre {num} dans `syllabus.md` : ne pas ré-expliquer les prérequis acquis (y faire référence sobrement si besoin) et ne pas divulguer les notions classées hors périmètre.
- Employer la terminologie exacte de `GLOSSARY.md` (jamais les termes `_À éviter_`). Si tu introduis un nouveau terme canonique prévu pour ce chapitre, ajoute-le proprement à `{course_dir}/GLOSSARY.md`.
- Écrire le corps LaTeX du chapitre dans `{tex_path}` (sans `\\documentclass` ni `\\begin{{document}}`), en utilisant les environnements disponibles dans `preamble.tex` (`intuition`, `definition`, `exemple`, `attention`, `aretenir`, `exercice`, `fichememo`).
- Écrire tous les corrigés détaillés des exercices dans `{sol_path}` (jamais juste sous les énoncés). À partir du chapitre 2, inclure au moins un exercice d'entrelacement/espacement mobilisant un chapitre précédent.
- Écrire un récapitulatif court (10 à 15 lignes max) dans `{recap_path}` selon le format de `syllabus-contract.md`.
{diagram_block}

Appelle `finish` avec :
- `chapter_slug`: `{slug}`
- `tex_path`: `{tex_path}`
- `sol_path`: `{sol_path}`
- `recap_path`: `{recap_path}`
- `diagrams`: la liste des schémas `diagram-design` spécifiés (`id`, `spec_path`, `html_path` dans `figures/src/{slug}-figXX.html`, `png_path` dans `figures/{slug}-figXX.png`, `title`), ou `[]` en mode TikZ natif.
"""
    return await agent(
        prompt=prompt,
        schema=CHAPTER_SCHEMA,
        role=f"Rédacteur Ch{num:02d}",
    )


chapter_results = await pipeline(list(enumerate(chapters)), draft_chapter)
for res in chapter_results:
    log(f"Chapitre {res['chapter_slug']} rédigé ({len(res['diagrams'])} schéma(s) `diagram-design`).")


# ---------------------------------------------------------------------------
# Phase 3b : Génération et export en parallèle des schémas (diagram-design)
# ---------------------------------------------------------------------------
phase("Phase 3b — Génération et export des schémas")
all_diagrams = [d for ch_res in chapter_results for d in ch_res["diagrams"]]

if not diagram_skill_dir or not all_diagrams:
    reason = "`diagram-design` absent (schémas en TikZ natif)" if not diagram_skill_dir else "aucun schéma externe spécifié"
    log(f"Étape Phase 3b ignorée : {reason}.")
    diagram_results = []
else:
    log(f"Génération en parallèle de {len(all_diagrams)} schéma(s) (Playwright={playwright_available}).")

    def render_diagram(diag: dict):
        diag_id = diag["id"]
        spec_path = str(diag["spec_path"]).replace("\\", "/")
        html_path = str(diag["html_path"]).replace("\\", "/")
        png_path = str(diag["png_path"]).replace("\\", "/")
        svg_path = str(PurePosixPath(html_path).with_suffix(".svg"))

        if playwright_available:
            export_instructions = (
                f"Exécuter avec l'interpréteur Python disponible (`python3` ou `python`) : "
                f"`python3 \"{diagram_skill_dir}/scripts/export_png.py\" \"{html_path}\" \"{png_path}\" 3` "
                f"(ou `python` si `python3` est absent) depuis `{course_dir}`, pour exporter le PNG haute définition (`scale=3`, fond transparent) vers `{png_path}`, puis vérifier que le fichier existe et est non vide. "
                f"Retourner `exported_path: \"{png_path}\"` et `exported_format: \"png\"`."
            )
        else:
            export_instructions = (
                f"Playwright n'est pas disponible : exécuter `python3 \"{diagram_skill_dir}/scripts/export_svg.py\" \"{html_path}\" \"{svg_path}\"` "
                f"(ou `python`) et vérifier que `{svg_path}` existe et est non vide. "
                f"Retourner `exported_path: \"{svg_path}\"` et `exported_format: \"svg\"`."
            )

        prompt = f"""Génère le schéma `{diag_id}` (« {diag['title']} ») avec le skill `diagram-design`.

## Lectures obligatoires
1. `{diagram_skill_dir}/SKILL.md`
2. `{course_dir}/.diagram-design` (vérifier `profile: default`, puis résoudre le profil `~/.diagram-design/profiles/default.md` selon `references/profiles.md` — ne jamais modifier le `style-guide.md` installé du plugin)
3. La fiche de spécification `{spec_path}`
4. La référence `type-*.md` correspondant exactement au type visuel choisi dans `{diagram_skill_dir}/references/` (et `semantic-patterns.md` si la fiche route vers un pattern sémantique).

## Consignes d'exécution
- Les spécifications (type visuel, preset, libellés, relations) sont déjà fixées par `{spec_path}` : **ne fais aucune pause de confirmation** et génère directement le fichier HTML+SVG autonome à `{html_path}`.
- Respecter le budget de densité de `diagram-design` (4 à 9 nœuds max, grille 4px, 1 à 2 nœuds focaux `accent`, libellés concis sans chevauchement).
- Si `{diagram_skill_dir}/scripts/self_check.py` existe, tu peux le lancer sur `{html_path}` pour vérifier la conformité HTML/SVG avant export.
- {export_instructions}

Appelle `finish` avec `id`, `html_path`, `exported_path`, `exported_format` et `notes`.
"""
        return agent(
            prompt=prompt,
            schema=DIAGRAM_SCHEMA,
            role=f"Schéma {diag_id}",
        )

    diagram_results = await parallel(all_diagrams, render_diagram)
    log(f"{len(diagram_results)} schéma(s) généré(s) et exporté(s).")


# ---------------------------------------------------------------------------
# Phase 3c : Passe style en parallèle (humanizer ou procédure autonome)
# ---------------------------------------------------------------------------
phase("Phase 3c — Réécriture naturelle")
style_mode = "humanizer" if humanizer_skill_path else "standalone-checklist"
log(f"Lancement de la passe style ({style_mode}) sur {len(chapter_results)} chapitre(s).")


def polish_chapter(ch_res: dict):
    slug = ch_res["chapter_slug"]
    tex_path = ch_res["tex_path"]
    sol_path = ch_res["sol_path"]

    if humanizer_skill_path:
        skill_block = (
            f"1. `{humanizer_skill_path}` (appliquer en **File mode**)\n"
            f"2. `{skill_dir}/references/voice-sample.md`\n"
            f"3. `{course_dir}/GLOSSARY.md`"
        )
        mode_note = "Applique le skill `humanizer` en **File mode** sur ces deux fichiers."
    else:
        skill_block = (
            f"1. `{skill_dir}/references/voice-sample.md` (exécuter intégralement la section 4 « Procédure autonome »)\n"
            f"2. `{course_dir}/GLOSSARY.md`"
        )
        mode_note = "Exécute la procédure autonome en 4 étapes de `voice-sample.md` sur ces deux fichiers."

    prompt = f"""Améliore le style rédactionnel du chapitre `{slug}` ({mode_note}).

## Lectures obligatoires
{skill_block}

## Fichiers à éditer en place
- `{tex_path}`
- `{sol_path}`

## Règles impératives
- Réécrire uniquement la prose pédagogique pour éliminer les tics d'écriture IA (antithèses gratuites, ouvertures théâtrales, chutes sentencieuses répétitives, triades forcées, tirets abusifs) tout en gardant intact le fond technique, les faits et les explications.
- Calibrer le ton et le rythme sur l'échantillon de `{skill_dir}/references/voice-sample.md` et conserver strictement les termes de `GLOSSARY.md`.
- **Préserver strictement la syntaxe LaTeX** : ne jamais modifier ni supprimer de macros (`\\chapter`, `\\section`, `\\label`, `\\ref`, `\\eqref`, `\\includegraphics`, `\\caption`), de blocs mathématiques (`$...$`, `\\[...\\]`, `align`, `equation`), d'environnements (`intuition`, `definition`, `exemple`, `attention`, `aretenir`, `exercice`, `fichememo`, `lstlisting`, `tikzpicture`), ni déséquilibrer les accolades.

Appelle `finish` avec `chapter_slug`, `edited_files`, `mode="{style_mode}"` et `summary`.
"""
    return agent(
        prompt=prompt,
        schema=STYLE_SCHEMA,
        role=f"Style {slug}",
    )


style_results = await parallel(chapter_results, polish_chapter)
for s_res in style_results:
    log(f"Passe style ({s_res['mode']}) terminée pour {s_res['chapter_slug']}: {s_res['summary']}")


# ---------------------------------------------------------------------------
# Phase 4a : Passe de cohérence globale et assemblage LaTeX
# ---------------------------------------------------------------------------
phase("Phase 4a — Cohérence globale et assemblage LaTeX")

diagram_manifest = "\n".join(
    f"- `{d['id']}` : format={d['exported_format']}, fichier=`{d['exported_path']}`"
    for d in diagram_results
) or "- (Aucun schéma `diagram-design` — schémas gérés en TikZ/PGFPlots natif)"

chapter_list_text = "\n".join(
    f"- Ch{ch['number']:02d} (`{ch['slug']}`) : `{course_dir}/chapters/{ch['slug']}.tex` | corrigés : `{course_dir}/solutions/{ch['slug']}-sol.tex`"
    for ch in chapters
)

assembly_prompt = f"""Effectue la passe de cohérence globale et assemble le projet LaTeX complet dans `{course_dir}`.

## Fichiers à consulter
- `{skill_dir}/references/latex-style.md`
- `{course_dir}/MISSION.md`
- `{course_dir}/RESOURCES.md`
- `{course_dir}/syllabus.md`
- `{course_dir}/GLOSSARY.md`
- Tous les récaps dans `{course_dir}/recaps/`
- Tous les chapitres et corrigés :
{chapter_list_text}
- État des schémas externes :
{diagram_manifest}

## Tâches à accomplir
1. **Cohérence inter-chapitres** : vérifier et lisser les transitions entre la fin du chapitre $i$ et le début du chapitre $i+1$, supprimer toute répétition involontaire d'exemples ou de définitions déjà acquises, vérifier la cohérence des notations et le respect strict de `GLOSSARY.md`.
2. **Intégrité des références & figures** :
   - Vérifier que chaque `\\ref{{...}}` / `\\eqref{{...}}` correspond à un `\\label{{...}}` existant.
   - Vérifier que chaque `\\includegraphics{{...}}` pointe vers un fichier PNG réel dans `{course_dir}/figures/`. Si un schéma n'a été exporté qu'en SVG (Playwright absent), le remplacer proprement par un schéma `tikz` lisible directement dans le `.tex` afin que tout compilateur LaTeX compile sans erreur (tout en conservant les fichiers HTML/SVG dans `figures/src/`).
3. **Génération des annexes et du maître** :
   - Écrire `{course_dir}/appendix-glossary.tex` à partir de `GLOSSARY.md` (`\\chapter*{{Glossaire}}` + entrée dans la table des matières).
   - Écrire `{course_dir}/appendix-solutions.tex` en regroupant les corrigés `solutions/*-sol.tex` par chapitre.
   - Écrire `{course_dir}/appendix-resources.tex` à partir de `RESOURCES.md`.
   - Écrire `{course_dir}/main.tex` (`\\documentclass[11pt,a4paper]{{report}}`, `\\input{{preamble.tex}}`, page de titre sobre issue de `MISSION.md`, `\\tableofcontents`, `\\include` de chaque chapitre, puis les annexes).
4. **Versions autonomes par chapitre** (si `build_standalone_chapters={build_standalone_chapters}`) :
   - Pour chaque chapitre, écrire `{course_dir}/chapters/<slug>-standalone.tex` à partir de `chapters/chapter-standalone.tex` en incluant le chapitre concerné.

Appelle `finish` avec `main_tex`, `standalone_files` et `fixes_applied`.
"""

assembly_result = await agent(
    prompt=assembly_prompt,
    schema=ASSEMBLY_SCHEMA,
    role="Cohérence & Assemblage",
)
log(f"Assemblage terminé : {assembly_result['main_tex']} ({len(assembly_result['fixes_applied'])} ajustement(s)).")


# ---------------------------------------------------------------------------
# Phase 4b : Compilation LaTeX (ou préparation BUILD.md / Overleaf si absent)
# ---------------------------------------------------------------------------
phase("Phase 4b — Compilation ou préparation du livrable")

if latex_engine == "none":
    compile_prompt = f"""Aucun compilateur LaTeX local n'est installé (`latex_engine=none`). Prépare le projet `{course_dir}` pour une compilation externe propre (local ultérieur ou Overleaf).

## Instructions
1. Vérifier structurellement tous les fichiers `.tex` (`main.tex`, `preamble.tex`, `chapters/*.tex`, `solutions/*.tex`, `appendix-*.tex`) via un court script Python :
   - Accolades `{{` / `}}` équilibrées (hors commentaires et commandes échappées)
   - Paires `\\begin{{...}}` / `\\end{{...}}` équilibrées
   - Chaque `\\ref{{...}}` a un `\\label{{...}}` correspondant et chaque `\\includegraphics{{...}}` pointe vers un fichier existant.
   - Corriger toute anomalie détectée.
2. Écrire `{course_dir}/BUILD.md` expliquant :
   - Comment importer le dossier `.zip` dans Overleaf (*New Project → Upload Project*, document principal `main.tex`, compilateur `LuaLaTeX` ou `pdfLaTeX`).
   - Comment compiler en local si l'utilisateur installe plus tard `tectonic`, `lualatex`, `xelatex` ou `pdflatex`.
3. Compter le nombre total de figures (`diagram-design` + `tikz`/`pgfplots`) dans les chapitres.

Appelle `finish` avec `engine_used="none"`, `pdf_path=""`, `standalone_pdfs=[]`, `page_count=0`, `warnings` (incluant une note indiquant que le PDF n'a pas été compilé localement faute de moteur LaTeX) et `diagram_count`.
"""
else:
    compile_prompt = f"""Compile et vérifie le manuel LaTeX dans `{course_dir}` (moteur demandé : `{latex_engine}`).

## Instructions
1. Détecter le compilateur si `latex_engine == "auto"` dans cet ordre de priorité : `lualatex`, `xelatex`, `pdflatex`, `tectonic`. Si aucun n'est trouvé, basculer sur le mode sans compilateur (vérification structurelle Python + rédaction de `{course_dir}/BUILD.md` pour Overleaf et retour `engine_used="none"`, `pdf_path=""`, `page_count=0`).
2. Depuis `{course_dir}`, exécuter le compilateur retenu avec un timeout de 60s par passe (ex. `lualatex -interaction=nonstopmode -halt-on-error main.tex` deux fois, ou `tectonic main.tex`) pour éviter tout blocage silencieux d'un gestionnaire de paquets interactif.
3. Inspecter `main.log` :
   - En cas d'erreur LaTeX, de référence indéfinie (`There were undefined references`), de `?` dans les renvois, d'image manquante ou d'`Overfull \\hbox` > 15pt, corriger les fichiers `.tex` concernés et recompiler jusqu'à obtenir un code de sortie 0 propre.
4. Si `build_standalone_chapters={build_standalone_chapters}` et la compilation principale a réussi, compiler également chaque `chapters/<slug>-standalone.tex` depuis `{course_dir}/chapters/`.
5. Vérifier que `{course_dir}/main.pdf` existe et est non vide, relever son nombre de pages et compter les figures incluses.

Appelle `finish` avec `engine_used`, `pdf_path`, `standalone_pdfs`, `page_count`, `warnings` et `diagram_count`.
"""

build_result = await agent(
    prompt=compile_prompt,
    schema=BUILD_SCHEMA,
    role="Compilation & Contrôle",
)

if build_result["pdf_path"]:
    log(
        f"PDF prêt ({build_result['engine_used']}) : {build_result['pdf_path']} "
        f"({build_result['page_count']} pages, {build_result['diagram_count']} schéma(s), "
        f"{len(build_result['standalone_pdfs'])} chapitre(s) autonome(s))."
    )
    print(
        f"Cours compilé ({build_result['engine_used']}) : {build_result['pdf_path']} "
        f"({build_result['page_count']} pages, {len(chapters)} chapitres, "
        f"{build_result['diagram_count']} schémas)."
    )
else:
    log(
        f"Projet LaTeX prêt sans compilation locale ({build_result['diagram_count']} schéma(s)). "
        f"Consulter {course_dir}/BUILD.md pour Overleaf ou compilation locale."
    )
    print(
        f"Projet LaTeX prêt dans {course_dir} ({len(chapters)} chapitres, "
        f"{build_result['diagram_count']} schémas). Voir BUILD.md pour compiler."
    )
