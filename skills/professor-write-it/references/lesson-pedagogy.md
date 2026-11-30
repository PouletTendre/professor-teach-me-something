# Pédagogie des leçons, mécanismes scientifiques et politique visuelle

Ce guide est la source de vérité rédactionnelle pour chaque chapitre (`chapters/ch{NN}-{slug}.tex`), ses corrigés (`solutions/ch{NN}-{slug}-sol.tex`), son **Récapitulatif de chapitre** (`recaps/ch{NN}-recap.md`) et l'**Annexe de synthèse entrelacée** (`appendix-synthesis.tex` + `solutions/synthesis-sol.tex`).

---

## 1. Architecture d'un chapitre et les 7 mécanismes fondés sur les preuves (papier A4)

Chaque chapitre respecte strictement son périmètre dans `syllabus.md` (3 à 5 notions nouvelles maximum, mobilisation sobre des prérequis acquis, aucune divulgation des notions ultérieures) et déploie les **7 mécanismes** pensés pour la lecture posée, le stylo et la révision sur papier :

1. **Rappel de réactivation (ouverture des chapitres 2+)** — environnement `reactivation` :
   - Ouvrir tout chapitre $N \ge 2$ par 2 à 3 questions flash ciblées portant sur les chapitres antérieurs à espacement croissant (`N-1`, `N-2`, `N-4`...).
   - Garder chaque question brève (réponse mentale ou notée en marge en moins de 2 minutes) ; renvoyer si besoin aux corrigés ou fiches précédentes.
2. **Pré-test / Échec productif (avant l'explication)** — environnement `pretest` + `\writezone[4]` :
   - Avant d'exposer le cœur du chapitre, poser 1 à 2 questions de prédiction ou un mini-problème diagnostique suivi de `\writezone` pour écrire une hypothèse au stylo avant de lire la suite.
3. **Montée en puissance par notions (3 à 5 notions max, double codage & contiguïté)** :
   Pour chaque notion nouvelle :
   - **Intuition & double codage** (`intuition`) : image mentale sobre + schéma clair. Toujours coller l'explication juste à côté ou immédiatement autour de la figure qu'elle commente (aucun renvoi lointain générateur de charge cognitive parasite).
   - **Définition canonique** (`definition`) : énoncé précis et notations conformes à `GLOSSARY.md`.
   - **Exemples résolus à effacement progressif** (`exemple` → `exempleatrous` + `\blankline`) :
     - D'abord un `exemple` entièrement résolu et annoté qui explique explicitement le *pourquoi* de chaque étape (pas seulement le calcul).
     - Ensuite un `exempleatrous` utilisant `\blankline[...]` pour faire compléter au stylo les étapes clés manquantes, juste avant le passage aux exercices autonomes.
   - **Cas contrastif / Contre-exemple** (`cascontrastif` + `\contrastpair{...}{...}{...}{...}`) :
     - Mettre en regard un cas valide et un cas limite qui échoue en ne faisant varier qu'un seul paramètre, pour borner exactement le domaine d'application du concept.
   - **Micro-pauses d'auto-explication** (`stopexplique`) :
     - Insérer 1 à 2 courtes pauses en cours de chapitre invitant l'apprenant à fermer les yeux ou masquer le paragraphe précédent et à reformuler le mécanisme ou justifier une étape clé avec ses propres mots.
   - **Pièges fréquents** (`attention`) : déminer les confusions classiques sans dramatisation.
4. **Synthèse & Fiche mémo** (`aretenir` + `fichememo`) :
   - Condenser l'essentiel dans `aretenir` puis dans un `fichememo` compact terminé par `\metacogcheck`.
   - Inclure une recommandation ciblée issue de `RESOURCES.md` (*Pour aller plus loin*).
5. **Exercices à titres neutres, entrelacement et corrigés séparés** (`exercice`) :
   - Donner aux exercices des **titres neutres** qui ne révèlent jamais la méthode ou le théorème à appliquer.
   - Dès le chapitre 2, entrelacer au moins un exercice combinant la notion du jour avec des notions des chapitres précédents.
   - Pour les QCM éventuels : options de longueur homogène et position de la bonne réponse variée.
   - Terminer chaque bloc `exercice` par `\metacogcheck` afin d'alimenter la calibration de confiance.
   - Écrire **tous les corrigés détaillés** dans `solutions/ch{NN}-{slug}-sol.tex` (jamais sous l'énoncé dans le chapitre) pour préserver le rappel actif sur papier.

## 2. Calibration métacognitive et Grille de révision espacée

- `\metacogcheck` imprime une ligne de cases à cocher (`Su` / `Hésité` / `À revoir` en français ; `Got it` / `Hesitated` / `Review` en anglais) sur chaque `exercice` et `fichememo`.
- Au niveau du manuel complet, `course_cli.py assemble` génère automatiquement la **Grille de révision espacée** (`J+1`, `J+3`, `J+7`, `J+21` en `fr` ; `D+1`, `D+3`, `D+7`, `D+21` en `en`) couvrant chaque chapitre à partir de `course.json`.

## 3. Annexe de synthèse entrelacée (`appendix-synthesis.tex`)

- Produite en fin de rédaction par un appel léger dédié lisant uniquement `MISSION.md`, `GLOSSARY.md` et les `recaps/ch*.md`.
- Contient **4 à 6 problèmes transversaux** combinant les notions de plusieurs chapitres, rédigés avec l'environnement dédié `\begin{synthese}[<titre neutre>] ... \metacogcheck \end{synthese}` (compteur autonome `S1..Sk` **sans aucun indice de chapitre ni de méthode**).
- Tous leurs corrigés détaillés (expliquant aussi *comment reconnaître la bonne méthode*) sont écrits dans `solutions/synthesis-sol.tex`, inclus automatiquement dans `appendix-solutions.tex` par `course_cli.py assemble`.

## 4. Format court des Récapitulatifs de chapitre (`recaps/ch{NN}-recap.md`)

Chaque chapitre produit à la fin de sa rédaction un fichier `recaps/ch{NN}-recap.md` de **10 à 15 lignes max**, servant de mémoire courte pour les chapitres suivants, l'**Annexe de synthèse entrelacée** et le micro-contrôle de transitions :

```markdown
# Récapitulatif — Ch{NN} : {Titre}

- **Notions posées** : {liste serrée des 3 à 5 notions désormais acquises}
- **Symboles & définitions** : {notations introduites et termes du glossaire utilisés}
- **Exemples utilisés** : {ancrages et cas du fil rouge déjà traités — ne pas répéter}
- **À réactiver plus tard** : {2 à 3 notions/questions clés à reprendre à N+1, N+2, N+4}
- **Transition vers Ch{NN+1}** : {1 phrase d'ouverture ou de fil conducteur}
```

## 5. Politique visuelle hybride (TikZ/PGFPlots par défaut, `diagram-design` groupé par chapitre)

- **Pertinence avant tout** : aucun plafond artificiel de figures ; insérer un schéma dès qu'il éclaire mieux qu'un paragraphe, en découpant au-delà de ~9 nœuds (vue d'ensemble + zooms).
- **TikZ / PGFPlots natif en ligne par défaut** : tracer directement dans le `.tex` les courbes mathématiques, axes, arbres compacts, tableaux de variations, automates simples et flux linéaires en utilisant exclusivement la palette éditoriale de `preamble.tex` (`InkColor`, `SlateColor`, `PaperTint`, `AccentColor`, `AccentTint`, `LinkColor`, `RuleColor`), avec boîtes sobres (`rounded corners=3pt, draw=SlateColor, fill=PaperTint, inner sep=6pt`) et flèches nettes (`->, >=stealth, thick, SlateColor`).
- **`diagram-design` réservé aux schémas complexes** : uniquement lorsque `diagram-design` et Playwright sont disponibles et que `syllabus.md` prévoit un schéma architectural, multi-couches ou conceptuel riche :
  1. Lors de la rédaction du chapitre, insérer `\includegraphics[width=0.92\linewidth]{figures/ch{NN}-fig{YY}.png}` dans le `.tex` et écrire sa fiche dans `figures/specs/ch{NN}-fig{YY}.md`.
  2. Lancer **un seul appel groupé par chapitre** (`diagram-design` en lot pour toutes les fiches du chapitre — jamais 1 agent par figure) pour générer tous les `figures/src/ch{NN}-fig{YY}.html`.
  3. Exporter tous les HTML en PNG `@3x` (ou SVG) en une passe déterministe (0 token) via `python3 <skill_dir>/scripts/course_cli.py export-diagrams <course_dir> --diagram-skill-dir <diagram_skill_dir> --json`.
- **Repli propre sans `diagram-design` ou sans Playwright** : dessiner tous les schémas en `TikZ` / `PGFPlots` natif directement dans le `.tex` avec la palette de `preamble.tex`, afin que le PDF compile sans erreur ni image manquante.

### Gabarit de fiche `figures/specs/ch{NN}-fig{YY}.md` (si `diagram-design` actif)

```markdown
# Spécification : ch{NN}-fig{YY}

- **Chapitre** : ch{NN}
- **Fichier HTML cible** : `figures/src/ch{NN}-fig{YY}.html`
- **Fichier PNG cible** : `figures/ch{NN}-fig{YY}.png`
- **Type visuel `diagram-design`** : `{Process | Architecture | Sequence | State machine | Tree | Layer stack | Data flow | Timeline | Quadrant}`
- **Preset de taille** : `doc-standard` (960px) ou `doc-wide` (1280px)
- **Langue des libellés** : `{fr | en}`
- **Nœuds focaux (`accent`, 1 à 2 max)** : {Noms exacts}
- **Éléments & relations (4 à 9 nœuds max)** : {Libellés courts et sens des flèches}
- **Légende LaTeX (`\caption`)** : {Phrase autonome}
```
