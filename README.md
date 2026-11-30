# professor-teach-me-something

Un ensemble de deux skills conformes au standard ouvert [Agent Skills](https://agentskills.io/home) qui transforme n'importe quel sujet en un **Manuel imprimable** A4 (LaTeX / PDF) structuré par chapitres, fondé sur les preuves des sciences cognitives et conçu pour économiser vos tokens.

Le dépôt suit une séparation stricte entre le **Skill de cadrage** (`professor-teach-me-something`) et le **Skill de production** (`professor-write-it`), reliés uniquement par un **Dossier de cours** autonome (`MISSION.md`, `RESOURCES.md`, `syllabus.md`, `GLOSSARY.md`, `course.json`).

---

## Philosophie du découpage en deux skills

1. **Skill de cadrage ([`professor-teach-me-something`](skills/professor-teach-me-something/SKILL.md))** :
   - Conduit l'entretien de cadrage par rounds (`grilling`), vérifie des sources primaires fiables et conçoit le programme complet avec le glossaire du domaine.
   - Fait valider le programme directement dans la conversation, puis enregistre le **Contrat de cours** (`MISSION.md`, `RESOURCES.md`, `syllabus.md`, `GLOSSARY.md`) et le manifeste `course.json` dans le **Dossier de cours**.
   - Ne charge aucune plomberie LaTeX, de schémas ou de compilation.
2. **Skill de production ([`professor-write-it`](skills/professor-write-it/SKILL.md))** :
   - Consomme uniquement un **Dossier de cours** déjà validé (`course.json` et les 4 fichiers du Contrat de cours).
   - Fabrique en une passe l'intégralité du **Manuel imprimable** A4 (`main.pdf` + PDF autonomes `chapters/*-standalone.pdf`, ou sources `.tex` du **Dossier de cours** + `BUILD.md` prêt pour Overleaf), gère l'ajout ultérieur de chapitres bonus et délègue toute la mécanique déterministe à Python.

Séparer ces deux rôles permet d'utiliser un modèle à fort raisonnement uniquement pour cadrer le programme, puis de basculer vers un modèle plus léger et plus rapide pour toute la phase de fabrication.

---

## Workflow recommandé en deux terminaux

### Terminal 1 — Cadrage (modèle de raisonnement fort)

Lancez le **Skill de cadrage** avec votre sujet :

```text
/professor-teach-me-something Je veux comprendre les bases de données relationnelles et l'indexation B-Tree en profondeur.
```

Le skill mène l'entretien, rassemble les sources primaires, vous présente le programme chapitre par chapitre dans le chat pour validation, écrit le **Dossier de cours** (par exemple `./bdd-btree/`) avec `course.json`, puis vous affiche la commande prête à copier pour l'étape suivante.

### Terminal 2 — Production (nouveau terminal sur un modèle plus léger de votre choix)

Ouvrez un **nouveau terminal** configuré sur un modèle plus rapide/économique (le skill est 100 % agnostique des modèles) et lancez le **Skill de production** :

```text
/professor-write-it ./bdd-btree
```

Variantes pratiques :
- **Auto-découverte sans argument** : si vous exécutez `/professor-write-it` dans le dossier du cours (ou son dossier parent immédiat), il détecte automatiquement `course.json`.
- **Désactiver la Passe style à la volée** : ajoutez votre préférence dans l'invocation ou réglez `"style_pass": false` dans `course.json` :
  ```text
  /professor-write-it ./bdd-btree sans passe style
  ```

À l'issue du run, le **Dossier de cours** contient le manuel complet `main.pdf`, les chapitres autonomes `chapters/ch*-standalone.pdf` (désactivables via `"build_standalone_chapters": false` dans `course.json`), les corrigés séparés et l'**Annexe de synthèse entrelacée**.

---

## Installation multi-skills

### Méthode recommandée (`npx skills add`)

```bash
# Installer les deux skills (cadrage + production) dans le projet courant
npx skills add PouletTendre/professor-teach-me-something

# Installer les deux skills globalement
npx skills add PouletTendre/professor-teach-me-something -g

# Installer un seul skill ciblé
npx skills add PouletTendre/professor-teach-me-something --skill professor-teach-me-something
npx skills add PouletTendre/professor-teach-me-something --skill professor-write-it
```

### Installation manuelle (git clone / copie)

Copiez les deux dossiers `skills/professor-teach-me-something/` et `skills/professor-write-it/` dans l'emplacement adapté à votre agent :

| Agent / IDE | Dossier global | Dossier projet (recommandé en équipe) |
|---|---|---|
| **Standard universel** | — | `.agents/skills/professor-teach-me-something/` et `.agents/skills/professor-write-it/` |
| **Antigravity** | `~/.gemini/config/skills/professor-teach-me-something/` et `~/.gemini/config/skills/professor-write-it/` | `.agents/skills/professor-teach-me-something/` et `.agents/skills/professor-write-it/` |
| **Claude Code** | `~/.claude/skills/professor-teach-me-something/` et `~/.claude/skills/professor-write-it/` | `.claude/skills/professor-teach-me-something/` et `.claude/skills/professor-write-it/` |
| **Codex** | `~/.codex/skills/professor-teach-me-something/` et `~/.codex/skills/professor-write-it/` | `.agents/skills/professor-teach-me-something/` et `.agents/skills/professor-write-it/` |
| **Cursor** | `~/.cursor/skills/professor-teach-me-something/` et `~/.cursor/skills/professor-write-it/` | `.cursor/skills/professor-teach-me-something/` et `.cursor/skills/professor-write-it/` |

---

## Les 7 mécanismes fondés sur les preuves du Manuel imprimable

Conçu pour l'impression A4, l'annotation au stylo et la mémorisation durable (localisation `fr` ou `en` dans `course.json`), chaque manuel intègre 7 mécanismes issus des sciences cognitives :

1. **Rappel de réactivation (`reactivation`, chapitres 2+)** : 2 à 3 questions flash en ouverture de chapitre à espacement croissant (`N-1`, `N-2`, `N-4`...) pour consolider les acquis avant d'introduire de nouvelles notions.
2. **Pré-test / Échec productif (`pretest` + `\writezone`)** : 1 à 2 questions de prédiction posées *avant* la théorie, accompagnées de lignes dédiées pour formuler une hypothèse au stylo avant de lire la réponse.
3. **Exemples résolus à effacement progressif (`exemple` → `exempleatrous` + `\blankline`)** : un exemple intégralement résolu et justifié (le *pourquoi* de chaque étape), suivi immédiatement d'un exemple à trous à compléter au stylo.
4. **Cas contrastif / Contre-exemple (`cascontrastif` + `\contrastpair`)** : mise en regard d'un cas valide et d'un cas limite qui échoue en ne variant qu'un seul paramètre, pour borner le domaine d'application d'une notion.
5. **Micro-pauses d'auto-explication (`stopexplique` — *Stop & Explique*)** : courtes pauses insérées dans le cours invitant à masquer le paragraphe précédent et à reformuler le mécanisme avec ses propres mots.
6. **Exercices entrelacés à titres neutres & Annexe de synthèse entrelacée** : aucun titre d'exercice ne dévoile la méthode attendue ; dès le chapitre 2, les exercices mêlent les notions antérieures et renvoient leurs corrigés en fin d'ouvrage (`appendix-solutions.tex`). L'**Annexe de synthèse entrelacée** (`appendix-synthesis.tex`) regroupe 4 à 6 problèmes transversaux multi-chapitres sans indice de chapitre ni de méthode.
7. **Calibration métacognitive & Grille de révision espacée (`\metacogcheck`)** : chaque exercice et fiche mémo se termine par les cases `Su` / `Hésité` / `À revoir` (ou `Got it` / `Hesitated` / `Review` en anglais), reliées à la **Grille de révision espacée** imprimée dans le manuel.

### Exploiter le manuel sur papier

- **Pendant la lecture d'un chapitre** : répondez au `Pré-test` au stylo avant de tourner la page, complétez l'`Exemple à trous`, faites les pauses `Stop & Explique` en marge, puis traitez les exercices sans regarder les corrigés. Cochez `Su`, `Hésité` ou `À revoir` après vérification.
- **Avec la Grille de révision espacée** : reportez votre niveau de confiance dans la grille (`J+1`, `J+3`, `J+7`, `J+21` en français ; `D+1`, `D+3`, `D+7`, `D+21` en anglais). À chaque échéance, testez-vous d'abord sur la fiche mémo et les exercices marqués `Hésité` ou `À revoir` *sans relire le cours au préalable*.
- **En fin de parcours avec l'Annexe de synthèse entrelacée** : abordez les 4 à 6 problèmes transversaux dans le désordre — l'objectif est d'identifier quelle notion ou méthode s'applique avant de passer à la résolution.

---

## Architecture d'économie de tokens

- **CLI Python déterministe à 0 token LLM ([`course_cli.py`](skills/professor-write-it/scripts/course_cli.py))** : script stdlib uniquement exécutant toute la plomberie hors LLM :
  - `init` : détecte le moteur LaTeX et Playwright, crée l'arborescence, copie et localise `preamble.tex` et `chapter-standalone.tex`.
  - `export-diagrams` : exporte en lot les HTML générés vers PNG `@3x` ou SVG.
  - `verify` : vérifie accolades, environnements `\begin`/`\end`, références croisées `\label`/`\ref`, fichiers `\includegraphics` non vides et termes `_À éviter_` de `GLOSSARY.md`.
  - `assemble` : génère `main.tex`, la **Grille de révision espacée**, les annexes (`appendix-glossary.tex`, `appendix-resources.tex`, `appendix-solutions.tex`) et les wrappers `chapters/*-standalone.tex`.
  - `compile` : compile `main.tex` et les chapitres autonomes avec rapport structuré, ou génère `BUILD.md` si aucun moteur LaTeX n'est présent.
- **Stratégie visuelle hybride** : les courbes, axes, arbres compacts et flux simples sont tracés en **TikZ / PGFPlots** natif directement dans le `.tex` ; `diagram-design` est réservé aux schémas complexes en **un seul appel groupé par chapitre** (jamais un agent par figure).
- **Mémoire courte et micro-contrôle de transitions** : chaque chapitre écrit un fichier `recaps/ch{NN}-recap.md` de 10 à 15 lignes max. La passe de cohérence finale lit uniquement `recaps/` et les fenêtres de transition (~25 lignes d'ouverture et de fin entre chapitres consécutifs), jamais le manuel complet.
- **Correction LaTeX conditionnelle** : un agent correcteur n'est invoqué que si `course_cli.py verify` ou `compile` détecte une anomalie réelle.
- **Zéro charge de contexte hors invocation** : les deux skills déclarent `disable-model-invocation: true` dans leur frontmatter YAML.
- **Agnosticisme total des modèles** : aucun nom ni tier de modèle n'est codé en dur ; chaque sous-agent ou agent `run_workflow` utilise `inherit`.

---

## Dépendances optionnelles et replis automatiques

Les deux skills fonctionnent **sans aucune dépendance obligatoire**. Le **Skill de production** détecte les outils disponibles et adapte la chaîne automatiquement :

| Capacité | Si présente (mode optimal) | Si absente (repli automatique) |
|---|---|---|
| **Compilateur LaTeX** | Détection auto : `lualatex`, `xelatex`, `pdflatex` ou `tectonic` → `main.pdf` + `chapters/*-standalone.pdf`. | Génère toutes les sources `.tex` vérifiées du **Dossier de cours** + `BUILD.md` prêt pour compilation locale ou import 1 clic dans **Overleaf**. |
| **Skill `diagram-design` + Playwright** | Schémas complexes en HTML/SVG exportés en PNG `@3x` transparent (via Playwright) ou en SVG (sans Playwright). | Schémas tracés directement en **TikZ / PGFPlots** natif avec la palette éditoriale sobre de `preamble.tex`. |
| **Skill `humanizer`** | **Passe style** en *File mode* sur chaque chapitre, ses corrigés et `appendix-synthesis.tex` (désactivable via `style_pass`). | Procédure autonome en 4 étapes et checklist anti-tics IA intégrées dans [`skills/professor-write-it/references/voice-sample.md`](skills/professor-write-it/references/voice-sample.md). |
| **Orchestration** | `run_workflow` (Antigravity) ou sous-agents natifs (`invoke_subagent`) avec parallélisme par chapitre. | Exécution séquentielle dans le contexte principal en s'appuyant sur `recaps/`. |

### Installer les bonus recommandés (facultatif)

- **LaTeX léger (tout OS)** : [Tectonic](https://tectonic-typesetting.github.io/), TeX Live (macOS/Linux) ou MiKTeX (Windows).
- **Playwright (pour l'export PNG `@3x` de `diagram-design`)** :
  ```bash
  pip install playwright
  python -m playwright install chromium
  ```

---

## Tests et terminologie du dépôt

- Exécuter la suite de tests complète (contrat multi-skills + CLI déterministe) :
  ```bash
  python3 -B -m unittest discover -s tests -v
  ```
- Le vocabulaire canonique du dépôt est documenté dans [`GLOSSARY.md`](GLOSSARY.md).

---

## Crédits et inspirations

- Approche d'entretien par rounds et pédagogie (*Mission*, *Resources*, *Glossary*, *Fluency vs Storage Strength*) inspirées des skills [`grilling`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) et [`teach`](https://github.com/mattpocock/skills/blob/main/skills/productivity/teach/SKILL.md) de Matt Pocock.
- Schémas éditoriaux via `diagram-design` et réécriture naturelle via `humanizer`.

Licence : [MIT](LICENSE).
