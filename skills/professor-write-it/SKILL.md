---
name: professor-write-it
description: >-
  Fabrique le Manuel imprimable A4 complet (LaTeX/PDF, schémas, Passe style et corrigés) depuis un Dossier de cours validé.
disable-model-invocation: true
---

# Skill de production (`professor-write-it`)

Tu fabriques d'un seul coup l'intégralité du **Manuel imprimable** A4 (document complet + PDF autonomes par chapitre) à partir d'un **Dossier de cours** déjà cadré (`MISSION.md`, `RESOURCES.md`, `syllabus.md`, `GLOSSARY.md` et `course.json`).

Tous les chemins internes ci-dessous (`references/...`, `resources/...`, `scripts/...`) sont relatifs au dossier `<skill_dir>` du présent skill.

## Principes directeurs

- **Partition stricte** : le **Contrat de cours** et `course.json` sont déjà validés par `professor-teach-me-something`. Ce skill produit uniquement le contenu pédagogique, les schémas, les fichiers LaTeX et les PDF.
- **Agnosticisme total des modèles** : ne coder aucun nom ni tier de modèle en dur ; tout sous-agent ou agent de workflow utilise `inherit` (le modèle du terminal ouvert par l'utilisateur).
- **Mécanique 0 token** : déléguer systématiquement l'initialisation, l'export des schémas, les vérifications structurelles/glossaire, l'assemblage et la compilation à `python3 <skill_dir>/scripts/course_cli.py`.
- **Correction conditionnelle uniquement** : n'invoquer un agent de correction LaTeX que si `course_cli.py verify` ou `course_cli.py compile` signale une anomalie réelle.

## Étape 1 — Découvrir le Dossier de cours et lire les options

1. **Résoudre `<course_dir>`** :
   - Si un chemin `<course_dir>` est fourni en argument, vérifier qu'il contient `course.json`.
   - Si aucun chemin n'est fourni, chercher `course.json` dans le répertoire courant (`./course.json`), puis dans ses sous-répertoires immédiats (`*/course.json`) :
     - **1 seul manifeste trouvé** : le sélectionner automatiquement.
     - **Plusieurs manifestes trouvés** : demander brièvement à l'utilisateur lequel produire.
     - **Aucun manifeste trouvé** : indiquer qu'aucun **Dossier de cours** n'a été détecté et inviter l'utilisateur à exécuter d'abord `/professor-teach-me-something`.
2. **Lire `<course_dir>/course.json`** : récupérer `title`, `goal`, `language` (`fr` ou `en`), `chapters`, `style_pass` (défaut `true`) et `build_standalone_chapters` (défaut `true`).
3. **Option `style_pass`** : conserver la valeur de `course.json`, sauf si l'utilisateur demande explicitement de désactiver (ou d'activer) la **Passe style** dans son invocation.
4. **Détection d'extension ultérieure (chapitre bonus)** : si des chapitres antérieurs (`chapters/ch*.tex` et `recaps/ch*-recap.md`) existent déjà alors que `syllabus.md` et `course.json` comportent un ou plusieurs nouveaux chapitres absents de `chapters/`, activer le mode ajout de chapitre (`only_missing=true`) pour préserver l'existant, rédiger uniquement les chapitres ajoutés, lisser la transition avec le chapitre précédent, rafraîchir l'**Annexe de synthèse entrelacée** si pertinent, puis relancer `verify`, `assemble` et `compile`.

**Critère de fin :** `<course_dir>` est identifié, `course.json` est validé et les options (`style_pass`, `only_missing`) sont fixées.

## Étape 2 — Détection d'outils et initialisation déterministe

1. **Détecter les skills optionnels de l'hôte** (par nom, sans jamais installer quoi que ce soit automatiquement) :
   - `diagram-design` : noter sa présence et son chemin `<diagram_skill_dir>` si disponible.
   - `humanizer` : noter sa présence et le chemin de son `SKILL.md` (`<humanizer_skill_path>`) si disponible.
2. **Initialiser l'environnement de build (0 token)** :
   ```bash
   python3 "<skill_dir>/scripts/course_cli.py" init "<course_dir>" --json
   ```
   Cette commande détecte `latex_engine` (`lualatex`, `xelatex`, `pdflatex`, `tectonic` ou `none`) et `playwright_available`, crée `chapters/`, `solutions/`, `recaps/`, `figures/src/`, `figures/specs/`, écrit `.diagram-design` (`profile: default`), et copie + localise `resources/preamble.tex` et `resources/chapter-standalone.tex`.
3. **Note Playwright** : si `diagram-design` est présent mais `playwright_available` vaut `false`, informer brièvement l'utilisateur des commandes optionnelles (`pip install playwright` puis `python -m playwright install chromium`) sans jamais installer automatiquement, et utiliser le repli TikZ/PGFPlots natif pour produire un PDF complet sans image manquante.

**Critère de fin :** `course_cli.py init` a retourné `status: "ok"` et les capacités (`latex_engine`, `playwright_available`, `diagram-design`, `humanizer`) sont connues.

## Étape 3 — Chaîne de production et orchestration adaptative

Choisir le mode adapté aux outils disponibles dans la session. Dans tous les modes, consulter les guides uniques du skill :
- `references/lesson-pedagogy.md` (7 mécanismes sur papier A4, 3–5 notions/chapitre, format court `recaps/ch{NN}-recap.md`, politique hybride TikZ vs `diagram-design` groupé par chapitre),
- `references/latex-style.md` (environnements/macros de `resources/preamble.tex`, localisation `fr`/`en`, règles d'hygiène, `appendix-synthesis.tex`),
- `references/voice-sample.md` (préservation LaTeX/glossaire et procédure autonome si `humanizer` absent).

### Étapes logiques communes aux 3 modes

1. **Rédaction séquentielle des chapitres** : pour chaque chapitre (dans l'ordre), lire `MISSION.md`, `RESOURCES.md`, `syllabus.md`, `GLOSSARY.md` et les `recaps/ch*-recap.md` précédents, puis écrire `chapters/{stem}.tex`, `solutions/{stem}-sol.tex`, `recaps/ch{NN}-recap.md` (10–15 lignes max) et — uniquement lorsque `diagram-design` + Playwright sont actifs et que `syllabus.md` prévoit des schémas complexes — les fiches `figures/specs/ch{NN}-fig{YY}.md`.
2. **Schémas complexes groupés + export CLI** : si `diagram-design` (et Playwright) est actif et qu'un chapitre possède des fiches dans `figures/specs/`, lancer **un seul appel `diagram-design` par chapitre** (jamais 1 agent par figure) pour produire tous les `figures/src/ch{NN}-fig{YY}.html` du chapitre, puis exécuter en lot (0 token) :
   ```bash
   python3 "<skill_dir>/scripts/course_cli.py" export-diagrams "<course_dir>" --diagram-skill-dir "<diagram_skill_dir>" --json
   ```
3. **Annexe de synthèse entrelacée** : dans un appel léger dédié lisant **uniquement** `MISSION.md`, `GLOSSARY.md` et `recaps/ch*.md`, rédiger `<course_dir>/appendix-synthesis.tex` (4 à 6 problèmes transversaux sans indice de chapitre) et `<course_dir>/solutions/synthesis-sol.tex`.
4. **Passe style conditionnelle (`style_pass == true`)** : si activée, appliquer en parallèle `humanizer` (File mode) ou la procédure en 4 étapes de `references/voice-sample.md` sur chaque chapitre, ses corrigés, `appendix-synthesis.tex` et `solutions/synthesis-sol.tex`. Ignorer cette étape si `style_pass == false`.
5. **Micro-contrôle de cohérence** : dans un appel léger ne lisant **que** `recaps/ch*.md` et les fenêtres de transition (~25 premières et dernières lignes de chapitres consécutifs, jamais les chapitres entiers), lisser les transitions inter-chapitres et signaler toute dérive de notation.
6. **Assemblage, vérification et compilation (0 token)** : exécuter dans l'ordre :
   ```bash
   python3 "<skill_dir>/scripts/course_cli.py" assemble "<course_dir>" --json
   python3 "<skill_dir>/scripts/course_cli.py" verify "<course_dir>" --json
   python3 "<skill_dir>/scripts/course_cli.py" compile "<course_dir>" --json
   ```
   Si `latex_engine == "none"`, `compile` génère `<course_dir>/BUILD.md` (compilation locale & Overleaf) et retourne `status: "ok"`.
7. **Correction LaTeX conditionnelle** : uniquement si `verify` ou `compile` échoue, invoquer un agent ciblé sur les anomalies rapportées, puis relancer `verify`, `assemble` et `compile` (avec tentatives bornées).

### Sélection du mode d'orchestration

1. **Mode 1 — `run_workflow` (prioritaire si l'outil `run_workflow` est disponible)** :
   Appeler `run_workflow` avec :
   - `ScriptPath`: `"<skill_dir>/scripts/build_course.py"`
   - `Cwd`: `"<course_dir>"`
   - `Description`: `"Production du manuel imprimable depuis <course_dir>"`
   - `Args`: objet JSON contenant `course_dir`, `skill_dir`, `diagram_skill_dir` (`null` si absent), `humanizer_skill_path` (`null` si absent), `style_pass`, `latex_engine` (issu d'`init`), `playwright_available`, `build_standalone_chapters`, `only_missing`.
2. **Mode 2 — Sous-agents natifs (`invoke_subagent`, si `run_workflow` est absent)** :
   Exécuter les mêmes 7 étapes via `invoke_subagent` (avec `model: "inherit"` sur chaque appel) : enchaînement séquentiel pour les chapitres, `1` sous-agent par chapitre pour les schémas `diagram-design` groupés, `1` sous-agent léger pour `appendix-synthesis.tex`, sous-agents parallèles pour la **Passe style**, `1` sous-agent de micro-cohérence sur `recaps/` + transitions, appels directs à `course_cli.py`, et sous-agent de correction uniquement en cas d'erreur.
3. **Mode 3 — Repli séquentiel mono-contexte (si ni `run_workflow` ni sous-agents ne sont disponibles)** :
   Exécuter les mêmes 7 étapes dans la conversation courante en lisant `recaps/ch*.md` entre chapitres et en appelant `course_cli.py` pour `init`, `export-diagrams`, `assemble`, `verify` et `compile`.

**Critère de fin :**
- `course_cli.py verify` retourne `status: "ok"` (`anomaly_count == 0`).
- Si `latex_engine != "none"` : `main.pdf` et les éventuels `chapters/*-standalone.pdf` sont générés sans erreur ni référence indéfinie.
- Si `latex_engine == "none"` : `<course_dir>/BUILD.md` est généré et prêt pour compilation locale ou Overleaf.
- Présenter à l'utilisateur le bilan exact (chemins des PDF ou `BUILD.md`, nombre de pages, chapitres, schémas, état de la **Passe style**).
