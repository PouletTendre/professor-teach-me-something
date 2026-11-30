# Conventions LaTeX du manuel imprimable (`lualatex` / `xelatex` / `pdflatex` / `tectonic`)

Le **Manuel imprimable** est conçu pour l'impression A4 (`bindingoffset=6mm`) avec une palette éditoriale sobre, localisée en **`fr`** ou **`en`**, et compatible avec **`lualatex`**, **`xelatex`**, **`pdflatex`** et **`tectonic`**.

## 1. Architecture des fichiers du Dossier de cours et rôle de `course_cli.py`

```text
<course_dir>/
├── course.json                    # Manifeste du cours (language, chapters, style_pass, build_standalone_chapters)
├── MISSION.md                     # Objectif & critères (lus par assemble pour la page de titre)
├── RESOURCES.md                   # Sources (assemblées en appendix-resources.tex)
├── syllabus.md                    # Contrat chapitre par chapitre
├── GLOSSARY.md                    # Termes canoniques & _À éviter_ (assemblé en appendix-glossary.tex, contrôlé par verify)
├── preamble.tex                   # Généré & localisé par `course_cli.py init` depuis `resources/preamble.tex`
├── main.tex                       # Généré par `course_cli.py assemble` (titre, TOC, Grille espacée, chapitres, annexes)
├── chapters/
│   ├── chapter-standalone.tex     # Copié par `course_cli.py init` depuis `resources/chapter-standalone.tex`
│   ├── ch01-<slug>.tex            # Corps du chapitre 1 (sans \documentclass ni \begin{document})
│   ├── ch01-<slug>-standalone.tex # Wrapper généré par `course_cli.py assemble`
│   └── ...
├── solutions/
│   ├── ch01-<slug>-sol.tex        # Corrigés du chapitre 1 (inclus par appendix-solutions.tex)
│   └── synthesis-sol.tex          # Corrigés de l'Annexe de synthèse entrelacée (inclus par appendix-solutions.tex)
├── recaps/
│   └── ch01-recap.md              # Récapitulatif court (10–15 lignes max)
├── figures/
│   ├── specs/ch01-fig01.md        # Fiches de spécification des schémas complexes (si diagram-design actif)
│   ├── src/ch01-fig01.html        # Sources HTML+SVG (1 appel diagram-design par chapitre)
│   └── ch01-fig01.png             # Exports PNG @3x (ou .svg) produits par `course_cli.py export-diagrams`
├── appendix-synthesis.tex         # Annexe de synthèse entrelacée (4–6 problèmes transversaux sans indice)
├── appendix-glossary.tex          # Généré par `course_cli.py assemble`
├── appendix-solutions.tex         # Généré par `course_cli.py assemble`
├── appendix-resources.tex         # Généré par `course_cli.py assemble`
└── BUILD.md                       # Généré par `course_cli.py compile` lorsque `latex_engine == none`
```

## 2. Environnements et macros disponibles (`resources/preamble.tex`)

Tous les environnements acceptent un titre optionnel entre crochets : `\begin{definition}[Titre] ... \end{definition}`.

### Environnements pédagogiques de base

| Environnement | Rôle | Aspect |
|---|---|---|
| `intuition` | Accroche, image mentale, analogie | Filet gauche `LinkColor`, fond `LinkTint` |
| `definition` | Définition canonique et notations | Filet gauche `InkColor`, fond `PaperTint` |
| `exemple` | Exemple résolu complet et annoté (*pourquoi*) | Filet gauche `SlateColor`, fond blanc |
| `attention` | Piège classique, erreur à éviter | Filet gauche `AccentColor`, fond `AccentTint` |
| `aretenir` | Synthèse des points clés | Cadre fin ardoise, fond `PaperTint` |
| `exercice` | Énoncé numéroté par chapitre (titre neutre) | Compteur automatique `Exercice N.M` |
| `synthese` | Problème transversal d'annexe (sans indice de chapitre) | Compteur autonome `S1`, `S2`... (`\ProfTitleSynthese`) |
| `fichememo` | Fiche de révision rapide (1 bloc compact) | Filet renforcé `InkColor`, fond `PaperTint` |

### Environnements et macros des 7 mécanismes scientifiques

| Symbole | Rôle | Exemple d'usage |
|---|---|---|
| `reactivation` | Rappel de réactivation en ouverture de Ch2+ | `\begin{reactivation}[Ch1] ... \end{reactivation}` |
| `pretest` | Pré-test / Échec productif avant explication | `\begin{pretest} ... \writezone[4] \end{pretest}` |
| `\writezone[N]` | Lignes d'écriture manuscrite au stylo (`N=4` par défaut) | `\writezone[5]` |
| `exempleatrous` | Exemple à effacement progressif à compléter au stylo | `\begin{exempleatrous} ... \blankline[4cm] ... \end{exempleatrous}` |
| `\blankline[L]` | Trait horizontal de réponse (`3.5cm` par défaut) | `\blankline[3cm]` |
| `cascontrastif` | Mise en regard d'un cas valide et d'un cas limite | `\begin{cascontrastif} \contrastpair{Valide}{...}{Échoue}{...} \end{cascontrastif}` |
| `\contrastpair{T1}{C1}{T2}{C2}` | Deux colonnes côte à côte séparées par un filet vertical | Comparaison à un seul paramètre modifié |
| `stopexplique` | Micro-pause d'auto-explication (`Stop & Explique`) | `\begin{stopexplique} Expliquez pourquoi... \end{stopexplique}` |
| `\metacogcheck` | Cases imprimables de calibration métacognitive | Placé en fin de chaque `exercice` et `fichememo` |

## 3. Localisation automatique (`fr` / `en`)

`course_cli.py init` injecte automatiquement la configuration linguistique entre `% __PROF_LOCALE_START__` et `% __PROF_LOCALE_END__` dans `preamble.tex` :
- **`fr`** : `\usepackage[french]{babel}`, libellés français (`Intuition`, `Définition`, `Rappel de réactivation`, `Pré-test --- Essayez avant de lire`, `Exemple à compléter`, `Cas contrastif`, `Stop \& Explique`, `Confiance : Su / Hésité / À revoir`), et **Grille de révision espacée** (`J+1`, `J+3`, `J+7`, `J+21`).
- **`en`** : `\usepackage[english]{babel}`, libellés anglais (`Intuition`, `Definition`, `Reactivation Recall`, `Pre-test --- Try Before Reading`, `Faded Example --- Fill In`, `Contrastive Case`, `Stop \& Explain`, `Confidence: Got it / Hesitated / Review`), et grille (`D+1`, `D+3`, `D+7`, `D+21`).

Les chapitres et annexes emploient directement les environnements et macros de `preamble.tex`, qui centralise `babel` et l'ensemble des libellés localisés.

## 4. Structure de `appendix-synthesis.tex` et `solutions/synthesis-sol.tex`

- **`appendix-synthesis.tex`** est inclus par `\include{appendix-synthesis}` dans `main.tex` :
  - Commencer par `\chapter*{...}`, `\addcontentsline{toc}{chapter}{...}` et `\markboth{...}{...}` (localisé selon `language`, ex. `Annexe de synthèse entrelacée` en `fr` ou `Interleaved Synthesis Appendix` en `en`).
  - Contenir 4 à 6 blocs `\begin{synthese}[<titre neutre sans indice de chapitre>] ... \metacogcheck \end{synthese}` (compteur autonome `S1..Sk`, indépendant du dernier chapitre).
  - Rédiger uniquement le corps de l'annexe : `main.tex` fournit seul `\documentclass`, le préambule et l'enveloppe `\begin{document}...\end{document}`.
- **`solutions/synthesis-sol.tex`** est appelé par `\input{solutions/synthesis-sol.tex}` à l'intérieur d'une `\section*{...}` dans `appendix-solutions.tex` :
  - Structurer uniquement par `\subsection*{...}` (un par problème transversal), car `appendix-solutions.tex` porte le `\chapter*{...}` et `main.tex` l'enveloppe du document.

## 5. Figures, tableaux, listes et renvois

- **Figures `diagram-design` (PNG `@3x`)** :
  ```latex
  \begin{figure}[htbp]
    \centering
    \includegraphics[width=0.92\linewidth]{figures/ch01-fig01.png}
    \caption{Description claire et autonome de la figure.}
    \label{fig:ch01-01}
  \end{figure}
  ```
- **Schémas `tikz` / `pgfplots`** : utiliser les couleurs de `preamble.tex` (`InkColor`, `SlateColor`, `AccentColor`, `LinkColor`, `PaperTint`, `AccentTint`, `LinkTint`, `RuleColor`).
- **Tableaux (`booktabs`)** : `\toprule`, `\midrule`, `\bottomrule` sans filets verticaux.
- **Listes (`enumitem`)** : `itemize` et `enumerate` (avec options `leftmargin=...`, `itemsep=...` si besoin).
- **Labels cohérents** : `chap:ch01`, `sec:ch01-nom`, `fig:ch01-01`, `tab:ch01-01`, `ex:ch01-01`, `eq:ch01-01`. Toute cible `\ref{...}` / `\eqref{...}` doit correspondre à un `\label{...}` existant, et tout `\includegraphics` doit pointer vers un fichier non vide (vérifié par `course_cli.py verify`).

## 6. Hygiène rédactionnelle des fragments LaTeX

- Échapper `_`, `%`, `&`, `#` dans le texte normal (`\_`, `\%`, `\&`, `\#`) ; laisser une ligne vide entre paragraphes au lieu d'utiliser `\\`.
- Rédiger dans `chapters/ch*.tex`, `solutions/*.tex` et `appendix-synthesis.tex` uniquement des fragments inclus : `main.tex` et `chapters/chapter-standalone.tex` portent seuls `\documentclass`, `\usepackage{...}` et `\begin{document}...\end{document}`.
