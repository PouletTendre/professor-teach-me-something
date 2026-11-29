# Pédagogie des leçons et politique visuelle

Ce guide régit la rédaction de chaque chapitre (`chapters/ch{NN}-*.tex`) et de ses corrigés (`solutions/ch{NN}-*-sol.tex`).

## 1. Architecture d'un chapitre (courbe d'apprentissage)

Chaque chapitre respecte le contrat défini dans `syllabus.md` et suit cette progression :

1. **Accroche & problème motivant** : partir d'une situation concrète ou d'une question qui donne envie de connaître la réponse (environnement `intuition`).
2. **Carte mentale du chapitre** : annoncer brièvement ce qui sera acquis (sans jargon prématuré) et appuyer sur un premier schéma d'ensemble si pertinent.
3. **Montée en puissance par notions** : pour chaque notion nouvelle (3 à 5 max par chapitre) :
   - **Intuition d'abord** (pour acquérir le *savoir*, réduire la difficulté au minimum : métaphore sobre, schéma clair).
   - **Mécanisme ou définition précise** (environnement `definition`, cohérent avec `GLOSSARY.md`).
   - **Exemple pas à pas** (environnement `exemple`, chiffres/cas concrets du fil rouge).
   - **Pièges fréquents** (environnement `attention`, erreurs classiques à déminer).
4. **Synthèse & Fiche mémo** :
   - Encadré `aretenir` résumant les idées directrices.
   - Encadré `fichememo` compact (formules, règles, schémas de décision) pensé pour la révision rapide après impression.
5. **Pour aller plus loin** : recommander **une** ressource primaire tirée de `RESOURCES.md` avec ce qu'elle apporte sur ce chapitre.
6. **Mise en pratique (`Skills` & rétention durable)** :
   - Des exercices progressifs dans l'environnement `exercice` (rappel actif sans relire le cours, application directe, puis transfert).
   - **À partir du chapitre 2** : inclure au moins un exercice d'**entrelacement / espacement** qui combine la notion du jour avec une notion d'un chapitre précédent.
   - **Règle anti-biais pour les QCM** : toutes les options doivent avoir à peu près la même longueur (en mots et en caractères) et la bonne réponse doit changer de position d'une question à l'autre.
   - Placer **tous les corrigés détaillés** dans `solutions/ch{NN}-*-sol.tex` (jamais juste sous l'énoncé) afin de préserver l'effort de rappel sur papier.

## 2. Politique des schémas (sans plafond artificiel)

- **Aucun maximum arbitraire** : un chapitre peut contenir 2, 5, 8 schémas ou davantage si chacun aide réellement le lecteur à comprendre une structure, un flux, un contraste ou une chronologie.
- **Test de pertinence** : avant de spécifier un schéma, vérifier que le lecteur en tirera plus d'enseignement que d'un court paragraphe ou d'un tableau à 3 colonnes.
- **Budget de lisibilité (`diagram-design`)** : garder environ **4 à 9 nœuds max par schéma**. Si un mécanisme comporte 14 étapes, produire une vue d'ensemble + un ou deux zooms détaillés plutôt qu'un seul schéma illisible.
- **Répartition des outils** :
  - Utiliser **`diagram-design`** (HTML → PNG `@3x` transparent) lorsqu'il est disponible pour les architectures, flux de données, séquences, machines à états, arbres, couches, chronologies, comparatifs, diagrammes conceptuels.
  - Réserver **`tikz` / `pgfplots`** aux tracés mathématiques exacts (courbes $f(x)$, repères orthonormés, géométrie vectorielle), ou comme repli général lorsque `diagram-design` / Playwright est absent.

### Mode sans `diagram-design` (repli TikZ / PGFPlots natif)

Si le skill `diagram-design` n'est pas installé (ou si Playwright manque pour rasteriser les PNG pour LaTeX), conserver exactement la même exigence visuelle (aucun plafond de schémas, 4 à 9 nœuds max par figure, split en vue d'ensemble + détail au-delà) en dessinant chaque schéma directement en `tikzpicture` dans le `.tex` :
- Utiliser exclusivement la palette éditoriale de `preamble.tex` : `InkColor` (bordures/texte principaux), `SlateColor` (flèches et sous-titres), `PaperTint` (fond neutre des nœuds), `AccentColor` / `AccentTint` (1 à 2 nœuds focaux max), `LinkColor` (flux externes).
- Garder des boîtes arrondies légères (`rounded corners=3pt, draw=SlateColor, fill=PaperTint, inner sep=6pt`), des flèches nettes (`->, >=stealth, thick, SlateColor`), des libellés courts et suffisamment d'espacement (`node distance`) pour éviter tout chevauchement à l'impression.

## 3. Format des fiches de spécification (`figures/specs/ch{NN}-fig{YY}.md`)

Le rédacteur crée une fiche dédiée pour chaque schéma prévu dans le chapitre, et insère dès la rédaction le bloc `\begin{figure}...\end{figure}` correspondant dans le `.tex` :

```markdown
# Spécification : ch{NN}-fig{YY}

- **Chapitre** : ch{NN}
- **Fichier HTML cible** : `figures/src/ch{NN}-fig{YY}.html`
- **Fichier PNG cible** : `figures/ch{NN}-fig{YY}.png`
- **Type visuel `diagram-design`** : `{ex. Process | Architecture | Sequence | State machine | Tree | Layer stack | Data flow | Timeline | Quadrant | Bar chart}`
- **Pattern sémantique (si applicable)** : `{ex. Fan-in queue / bottleneck | Lifecycle phase map | aucun}`
- **Preset de taille** : `doc-standard` (largeur 960px) ou `doc-wide` (largeur 1280px)
- **Langue des libellés** : `{fr}`
- **Nœuds focaux (`accent`, 1 à 2 max)** : {Noms exacts des 1 ou 2 nœuds mis en valeur}

## Contenu exact à dessiner
- **Titre / Eyebrow** : ...
- **Éléments / Nœuds** (libellés courts) : ...
- **Relations / Flèches** (sens + étiquette courte) : ...
- **Légende LaTeX (`\caption`)** : ...
- **But pédagogique** : {Ce que le lecteur doit saisir en 5 secondes}
```
