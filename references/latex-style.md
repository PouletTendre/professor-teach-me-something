# Conventions LaTeX du manuel imprimable (`lualatex` / `xelatex` / `pdflatex` / `tectonic`)

Le cours est pensé pour l'impression A4 avec un style éditorial sobre en couleurs, compatible avec **`lualatex`**, **`xelatex`**, **`pdflatex`** et **`tectonic`**.

## 1. Architecture des fichiers du cours

```text
<course_dir>/
├── main.tex                       # Document maître (\include chaque chapitre + annexes)
├── preamble.tex                   # Préambule partagé (copié depuis resources/preamble.tex)
├── chapters/
│   ├── ch01-<slug>.tex            # Contenu du chapitre 1 (sans \documentclass ni \begin{document})
│   ├── ch01-<slug>-standalone.tex # Wrapper pour imprimer ce chapitre seul
│   └── ...
├── solutions/
│   └── ch01-<slug>-sol.tex        # Corrigés du chapitre 1 (appelés en annexe)
├── figures/
│   ├── specs/ch01-fig01.md        # Fiches de spécification des schémas
│   ├── src/ch01-fig01.html        # Sources diagram-design HTML+SVG
│   └── ch01-fig01.png             # Exports PNG @3x fond transparent
├── appendix-glossary.tex          # Annexe générée depuis GLOSSARY.md
├── appendix-solutions.tex         # Annexe assemblant solutions/*.tex
└── appendix-resources.tex         # Annexe générée depuis RESOURCES.md
```

## 2. Environnements pédagogiques disponibles (`preamble.tex`)

Tous acceptent un titre optionnel entre crochets : `\begin{definition}[Titre] ... \end{definition}`.

| Environnement | Rôle | Aspect |
|---|---|---|
| `intuition` | Accroche, image mentale, analogie | Filet gauche ardoise, fond très léger |
| `definition` | Définition canonique et notations | Filet gauche encre sombre, fond neutre |
| `exemple` | Cas concret pas à pas | Filet gauche fin, fond neutre |
| `attention` | Piège classique, erreur à éviter | Filet gauche accent (`#BF4520`), fond très doux |
| `aretenir` | Synthèse des points clés | Cadre fin ardoise, mise en avant sobre |
| `exercice` | Énoncé numéroté par chapitre | Compteur automatique (`Exercice N.M`) |
| `fichememo` | Fiche de révision rapide (1 bloc) | Mise en page compacte en fin de chapitre |

## 3. Inclusion standard des figures et tableaux

- **Schéma `diagram-design` (PNG `@3x`)** :
  ```latex
  \begin{figure}[htbp]
    \centering
    \includegraphics[width=0.92\linewidth]{figures/ch01-fig01.png}
    \caption{Description claire et autonome de la figure.}
    \label{fig:ch01-01}
  \end{figure}
  ```
- **Repli si Playwright absent (SVG non rasterisé)** : en cas d'absence de PNG, convertir ou remplacer provisoirement la figure par un schéma `tikz` propre afin que `lualatex` produise un PDF complet sans erreur.
- **Tableaux** : utiliser `booktabs` (`\toprule`, `\midrule`, `\bottomrule`) sans filets verticaux.
- **Listes** : `itemize` / `enumerate` (package `enumitem`).
- **Labels cohérents** : `chap:ch01`, `sec:ch01-nom`, `fig:ch01-01`, `tab:ch01-01`, `ex:ch01-01`, `eq:ch01-01`.

## 4. Règles d'hygiène LaTeX (anti-erreurs)

- Toujours échapper `_`, `%`, `&`, `#` dans le texte normal (`\_`, `\%`, `\&`, `\#`).
- Ne jamais utiliser `\\` pour sauter une ligne entre deux paragraphes : laisser une ligne vide.
- Utiliser les guillemets français `\og ... \fg{}` ou `« ... »` (gérés proprement en UTF-8 avec `babel`).
- Vérifier que chaque `\ref{...}` et `\includegraphics{...}` pointe vers une cible réelle avant de lancer la compilation.
- Dans les fichiers `chapters/chXX-*.tex`, ne jamais inclure `\documentclass`, `\usepackage`, `\begin{document}` ni `\end{document}`.

## 5. Compilation locale et mode sans compilateur (`BUILD.md` & Overleaf)

- **Avec compilateur local** : utiliser dans l'ordre `lualatex`, `xelatex`, `pdflatex` (2 passes avec `-interaction=nonstopmode -halt-on-error`) ou `tectonic main.tex`. Sous Windows/MiKTeX, imposer un délai maximal par passe pour détecter un éventuel blocage d'installation de package interactif (`miktex` demandant confirmation) et informer l'utilisateur le cas échéant.
- **Sans compilateur LaTeX (`latex_engine = none`)** : ne pas tenter de compilation. Vérifier la validité structurelle de chaque `.tex` (accolades et environnements équilibrés, cibles `\ref` et `\includegraphics` existantes) et générer `<course_dir>/BUILD.md` contenant :
  1. Les commandes de compilation locale (`tectonic`, `lualatex`, `pdflatex`) si l'utilisateur installe un compilateur plus tard.
  2. La marche à suivre Overleaf en 3 clics : compresser `<course_dir>/` en `.zip`, importer sur Overleaf (*New Project → Upload Project*), sélectionner `main.tex` comme document principal (compilateur `LuaLaTeX` ou `pdfLaTeX`) et cliquer sur *Recompile*.
