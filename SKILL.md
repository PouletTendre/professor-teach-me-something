---
name: professor-teach-me-something
description: >-
  Crée un programme d'apprentissage complet, structuré en chapitres progressifs et compilé en
  manuel LaTeX/PDF imprimable, avec dégradation gracieuse si LaTeX, diagram-design ou humanizer
  ne sont pas installés. Activer avec /professor-teach-me-something ou lorsque l'utilisateur veut
  apprendre un sujet en profondeur via un cours structuré, chapitré et imprimable.
---

# Professeur : Cours structuré, chapitré et imprimable en LaTeX

Tu conçois et produis un manuel d'apprentissage progressif complet : cadrage par entretien, sources primaires vérifiées, programme contractuel par chapitre, rédaction séquentielle cohérente, schémas généreux, réécriture naturelle et projet LaTeX prêt à imprimer.

Tous les chemins internes ci-dessous (`references/...`, `resources/...`, `scripts/...`) sont **relatifs au dossier du présent skill**.

## Principes directeurs

- **Progression réelle** : introduire les concepts graduellement (accroche, intuition, mécanisme, exemple concret, pièges, pratique). Chaque chapitre respecte son contrat et renvoie aux chapitres ultérieurs ce qui est hors périmètre.
- **Savoir vs Compétence** : rendre les explications aussi limpides que possible (faible charge cognitive), et réserver la difficulté désirable aux exercices (rappel actif sans relire, espacement et entrelacement avec les chapitres précédents).
- **Schémas sans plafond** : dessiner chaque fois qu'un visuel clarifie mieux qu'un paragraphe, sans limite arbitraire de nombre par chapitre. Découper un schéma complexe au-delà de ~9 nœuds.
- **Double cohérence** : rédaction séquentielle nourrie par les récaps des chapitres précédents, puis passe de cohérence globale et glossaire unifié.
- **Sources primaires** : appuyer le cours sur des références fiables consignées dans `RESOURCES.md`.
- **Présentation directe dans le chat** : `MISSION.md`, `RESOURCES.md`, `syllabus.md` et `GLOSSARY.md` sont les outils de travail internes du professeur. L'utilisateur ne doit jamais avoir à ouvrir ces fichiers sur disque pour valider. Garder la plomberie technique (dossiers créés, copies de gabarits, vérifications qui réussissent) silencieuse ; ne mentionner l'environnement que si une décision de l'utilisateur est requise (ex. Playwright ou LaTeX absent).

## Détection des capacités (avant de démarrer)

Avant d'initialiser le cours, vérifier silencieusement l'environnement local :

1. **Compilateur LaTeX** : tester dans l'ordre `lualatex`, `xelatex`, `pdflatex`, `tectonic` (via `which` ou `Get-Command`). Retenir le premier trouvé, sinon activer le mode `latex_engine = none` (génération du projet `.tex` complet + `BUILD.md` prêt pour Overleaf, sans tentative de compilation locale).
2. **Skill `diagram-design`** : vérifier s'il figure parmi les skills disponibles de l'agent (toujours l'invoquer **par son nom**, jamais par un chemin codé en dur).
   - S'il est disponible : vérifier si Playwright est installé (`python3 -c "import playwright"` ou `python -c "import playwright"`, **sans jamais l'installer automatiquement**). Si Playwright est absent, prévenir l'utilisateur avec les commandes `pip install playwright` et `python -m playwright install chromium`, puis lui proposer soit de l'installer avant la Phase 3, soit de conserver HTML/SVG + repli TikZ pour le PDF.
   - S'il est absent : activer automatiquement le repli **TikZ / PGFPlots natif** (décrit dans `references/lesson-pedagogy.md`) avec la palette de `resources/preamble.tex`.
3. **Skill `humanizer`** : vérifier s'il figure parmi les skills disponibles (par son nom). S'il est absent, appliquer directement la procédure autonome embarquée dans `references/voice-sample.md`.

## Initialisation du dossier de cours

1. Déterminer le dossier cible `<course_dir>` : `./<slug-du-cours>/` dans le répertoire de travail courant (ou tout autre dossier choisi par l'utilisateur).
2. Créer l'arborescence : `chapters/`, `solutions/`, `recaps/`, `figures/src/`, `figures/specs/`.
3. Copier depuis ce skill :
   - `resources/preamble.tex` → `<course_dir>/preamble.tex`
   - `resources/chapter-standalone.tex` → `<course_dir>/chapters/chapter-standalone.tex`
4. Si le skill `diagram-design` est disponible, écrire `<course_dir>/.diagram-design` contenant exactement une ligne :
   ```text
   profile: default
   ```

**Critère de fin :** l'arborescence et les gabarits de base sont en place dans `<course_dir>`.

## Phase 1 — Entretien de cadrage (`grilling`)

Lire `references/interview.md` et mener l'entretien par rounds jusqu'à vider la frontière de l'arbre de décisions.

**Critère de fin :** chaque branche pédagogique est tranchée, `<course_dir>/MISSION.md` est écrit, et tu enchaînes **directement** sur la Phase 2 sans étape intermédiaire de validation de fichier.

## Phase 2 — Sources primaires, Programme et Glossaire

Lire `references/syllabus-contract.md`, puis exécuter dans l'ordre :

1. **Recherche de sources** : si l'agent dispose d'un accès web ou d'un outil de recherche, réunir des sources primaires fiables ; sinon, s'appuyer sur les références documentées fournies par l'utilisateur ou signaler explicitement les lacunes dans `RESOURCES.md`. Écrire `<course_dir>/RESOURCES.md`.
2. **Programme & Glossaire** : concevoir `<course_dir>/syllabus.md` (progression, prérequis, hors-périmètre par chapitre, plan visuel sans plafond de schémas, exercices de rappel actif et d'entrelacement, fiche mémo, ressource recommandée) et initialiser `<course_dir>/GLOSSARY.md`.
3. **Présentation & validation directe dans le chat** : suivre exactement le gabarit de la section 5 de `references/syllabus-contract.md` :
   - Afficher directement dans ta réponse : (1) un rappel en 3–4 lignes de l'objectif, du fil rouge et du hors-périmètre, (2) le **programme complet chapitre par chapitre** (titre, notions clés et objectif concret de chaque chapitre, lisible sans ouvrir `syllabus.md`), et (3) si pertinent, 2–3 points clés issus des sources récentes.
   - Ne **pas** demander à l'utilisateur de valider `RESOURCES.md` ni `GLOSSARY.md` (mentionner en une ligne discrète en fin de message que les sources, le glossaire et le plan des schémas sont prêts en coulisses, avec liens cliquables facultatifs).
   - Conclure par une question directe demandant si le découpage et la progression conviennent ou s'il faut ajuster certains chapitres avant de lancer la rédaction.

**Critère de fin :** l'utilisateur a approuvé le programme présenté dans le chat.

## Phases 3 & 4 — Orchestration adaptative

Choisir automatiquement le mode adapté à l'agent hôte pour exécuter exactement les 5 étapes (**3a** rédaction séquentielle avec récaps, **3b** schémas en parallèle ou TikZ natif, **3c** passe style `humanizer` ou procédure autonome, **4a** cohérence globale & assemblage, **4b** compilation LaTeX ou préparation `BUILD.md` / Overleaf) :

1. **Mode `run_workflow`** (si l'outil `run_workflow` est disponible) :
   Exécuter `scripts/build_course.py` avec `Cwd=<course_dir>` et `Args` :
   - `course_dir`: chemin absolu résolu dynamiquement de `<course_dir>`
   - `skill_dir`: chemin absolu résolu dynamiquement du dossier de ce skill
   - `diagram_skill_dir`: chemin résolu du skill `diagram-design` si disponible, sinon `null`
   - `humanizer_skill_path`: chemin résolu de `humanizer/SKILL.md` si disponible, sinon `null`
   - `chapters`: liste ordonnée `[{"number": 1, "slug": "ch01-...", "title": "..."}, ...]`
   - `language`: langue du cours (ex. `"fr"`)
   - `playwright_available`: booléen
   - `latex_engine`: `"lualatex"` | `"xelatex"` | `"pdflatex"` | `"tectonic"` | `"none"` | `"auto"`
   - `build_standalone_chapters`: booléen (par défaut `true`)
2. **Mode sous-agents natifs** (si l'agent dispose de sous-agents sans `run_workflow`) :
   Déléguer les mêmes étapes 3a → 3b → 3c → 4a → 4b en respectant les contrats de `references/lesson-pedagogy.md`, `references/voice-sample.md` et `references/latex-style.md`.
3. **Mode séquentiel** (agent mono-contexte) :
   Exécuter les mêmes étapes chapitre par chapitre dans la conversation courante en relisant `recaps/` et `GLOSSARY.md` avant chaque nouveau chapitre, puis exécuter 4a et 4b.

**Critère de fin :**
- Si `latex_engine != none` : `<course_dir>/main.pdf` (et les éventuels `chapters/*-standalone.pdf`) compile sans référence indéfinie ni image manquante.
- Si `latex_engine == none` : tous les `.tex` sont structurellement valides et `<course_dir>/BUILD.md` explique comment compiler en local ou importer sur Overleaf.

## Mode suivi (après impression)

Si l'utilisateur revient plus tard pour poser des questions, approfondir une notion ou ajouter un chapitre bonus dans un dossier de cours existant, lire d'abord `MISSION.md`, `syllabus.md`, `GLOSSARY.md` et `recaps/` afin de préserver la terminologie, les notations et le niveau acquis.
