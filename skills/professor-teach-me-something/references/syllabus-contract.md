# Contrat de cours (`RESOURCES.md`, `syllabus.md`, `GLOSSARY.md`, `course.json`)

Avant toute rédaction de cours, figer dans `<course_dir>` les quatre fichiers contractuels complémentaires à `MISSION.md` : `RESOURCES.md`, `syllabus.md`, `GLOSSARY.md` et `course.json`.

---

## 1. `RESOURCES.md` — Sources primaires vérifiées

S'appuyer sur des sources vérifiées (livres de référence, documentations officielles, articles scientifiques, cours universitaires reconnus) et écarter les contenus superficiels ou promotionnels.

```markdown
# Ressources : {Sujet}

## Savoir (Sources primaires)
- [Type : _Titre_ par Auteur](https://url)
  Ce que la source couvre et pour quels chapitres s'en servir.

## Sagesse (Communautés & pratique)
- [Nom de la communauté / atelier](https://url)
  Utile pour confronter sa pratique et poser des questions avancées.

## Lacunes identifiées
- {Zone mal couverte par les sources disponibles, le cas échéant}
```

---

## 2. `syllabus.md` — Programme contractuel et mécanismes cognitifs

Le programme empêche le cours monolithique, évite les redites et interdit de divulguer trop tôt les notions futures. Chaque chapitre planifie explicitement les **7 mécanismes fondés sur les preuves** et la **répartition visuelle sobre** :

1. **Rappel de réactivation (Ch2+)** : réactiver des notions clés des chapitres précédents selon un espacement croissant (`N-1`, `N-2`, `N-4`...).
2. **Pré-test / Échec productif** : poser 1 à 2 questions de prédiction ou de diagnostic *avant* l'explication pour activer les représentations existantes et préparer l'encodage.
3. **Exemples résolus & effacement progressif** : faire suivre un exemple entièrement guidé par un exemple à trous que l'apprenant complète au stylo.
4. **Cas contrastif / Contre-exemple** : exhiber la frontière où la règle ou l'intuition cesse de s'appliquer afin de prévenir les confusions fréquentes.
5. **Micro-pauses d'auto-explication (`Stop & Explique`)** : ménager de courtes pauses invitant à reformuler le mécanisme ou justifier une étape clé.
6. **Exercices entrelacés sans indice de méthode + Annexe de synthèse entrelacée** : donner aux exercices des titres neutres (sans révéler la méthode attendue), entrelacer dès le chapitre 2 avec les notions antérieures, et prévoir les problèmes transversaux de l'**Annexe de synthèse entrelacée**.
7. **Calibration métacognitive & Grille de révision espacée** : associer chaque exercice à une auto-évaluation de confiance qui alimente la **Grille de révision espacée** (`J+1`, `J+3`, `J+7`, `J+21`) imprimée dans le **Manuel imprimable**.

Pour la **répartition visuelle**, utiliser **TikZ / PGFPlots natif en ligne par défaut** (courbes mathématiques, axes, arbres compacts, flux simples, tableaux de variations) et réserver **`diagram-design`** aux schémas conceptuels ou architecturaux complexes (multi-couches, cartes mentales riches, pipelines non triviaux). Aucun plafond artificiel de schémas : prévoir un visuel dès qu'il éclaire mieux qu'un paragraphe, en découpant au-delà de ~9 nœuds.

### Structure obligatoire de `syllabus.md`

```markdown
# Programme : {Sujet}

## Vue d'ensemble de la progression
{Paragraphe expliquant l'arc pédagogique du chapitre 1 au dernier chapitre : comment chaque palier prépare le suivant.}

## Fil rouge
{Exemple ou système réel qui traverse plusieurs chapitres.}

---

## Chapitre {N} : {Titre}
- **Slug** : `ch{NN}-{slug}`
- **Prérequis acquis** : {Notions supposées connues issues des chapitres 1..N-1 — acquises, à mobiliser sans les ré-expliquer}
- **Notions à réactiver** : {Pour Ch2+ : notions ciblées à réactiver en ouverture depuis N-1, N-2, N-4... ; pour Ch1 : diagnostic initial}
- **Objectifs opérationnels** : {Ce que le lecteur saura faire ou expliquer en fin de chapitre}
- **Pré-test / Échec productif** : {1 à 2 questions de prédiction ou de diagnostic posées avant l'explication}
- **Notions nouvelles (3 à 5 max)** :
  1. {Notion 1}
  2. {Notion 2}
- **Exemples résolus & effacement progressif** : {Exemple résolu pas à pas suivi de sa variante à effacement progressif}
- **Cas contrastif / Contre-exemple** : {Cas limite ou contre-exemple clarifiant les frontières de la notion}
- **Micro-pauses Stop & Explique** : {1 à 2 questions brèves d'auto-explication intégrées au fil du chapitre}
- **Hors périmètre (réservé pour plus tard)** : {Ce qui appartient aux chapitres suivants}
- **Répartition visuelle (`TikZ` / `PGFPlots` vs `diagram-design`)** :
  - `ch{NN}-fig01` — {Rôle pédagogique} (`TikZ` | `PGFPlots` natif par défaut)
  - `ch{NN}-fig02` — {Rôle pédagogique} (`diagram-design` réservé aux schémas complexes, taille : `doc-standard` | `doc-wide`)
- **Exercices (titres neutres, entrelacement & calibration métacognitive)** : {Énoncés à titres neutres sans indice de méthode, rappel actif, entrelacement Ch2+ avec notions antérieures, calibration métacognitive pour la Grille de révision espacée}
- **Fiche mémo** : {Éléments clés à condenser sur la fiche de synthèse du chapitre}
- **Ressource primaire recommandée** : {1 référence issue de `RESOURCES.md`}

---

## Annexe de synthèse entrelacée & Grille de révision espacée
- **Annexe de synthèse entrelacée** : {4 à 6 pistes de problèmes transversaux combinant plusieurs chapitres sans indice de méthode}
- **Grille de révision espacée** : {Paliers `J+1`, `J+3`, `J+7`, `J+21` couvrant l'ensemble des chapitres du manuel}
```

---

## 3. `GLOSSARY.md` — Terminologie canonique

Un vocabulaire unifié évite qu'un chapitre n'emploie un terme et qu'un autre en utilise un synonyme ambigu.

```markdown
# Glossaire : {Sujet}

{1 à 2 phrases décrivant le domaine couvert par ce glossaire.}

## Termes

**{Terme canonique}** :
{Définition serrée en 1 à 2 phrases : ce que le terme EST, en réutilisant si possible les autres termes déjà définis.}
_À éviter_ : {Synonymes flous ou termes bannis dans ce cours}
_Note d'ambiguïté_ : {Optionnel — sens précis retenu ici si le domaine emploie ce mot de plusieurs façons}
```

---

## 4. `course.json` — Manifeste structuré du Dossier de cours

Écrire `<course_dir>/course.json` exactement selon le schéma canonique ci-dessous afin que le **Skill de production** (`professor-write-it`) consomme le **Dossier de cours** de manière déterministe :

```json
{
  "title": "Titre du cours",
  "goal": "Objectif court du cours en une phrase",
  "language": "fr",
  "chapters": [
    {"number": 1, "slug": "ch01-introduction", "title": "Titre du chapitre 1"}
  ],
  "style_pass": true,
  "build_standalone_chapters": true
}
```

Spécification des champs :
- `title` (`string`) : titre du **Manuel imprimable**.
- `goal` (`string`) : objectif court / sous-titre issu de `MISSION.md`.
- `language` (`"fr"` | `"en"`) : langue du cours (`"fr"` par défaut).
- `chapters` (`array`) : liste ordonnée des chapitres ; chaque entrée comporte `number` (`integer` commençant à `1`), `slug` (`ch{NN}-{slug}` identique à `syllabus.md`) et `title` (`string`).
- `style_pass` (`boolean`, défaut `true`) : active ou désactive la **Passe style** lors de la production.
- `build_standalone_chapters` (`boolean`, défaut `true`) : active ou désactive la production d'un PDF autonome par chapitre en plus du manuel complet.

---

## 5. Présentation du programme dans le chat (Gate de validation)

L'utilisateur valide ce qu'il lit **directement dans la conversation**, sans jamais devoir ouvrir les fichiers du **Dossier de cours**. Présenter le programme selon ce gabarit lisible :

```markdown
Voici la proposition de programme pour **{Sujet}** :

- **Objectif** : {1 phrase}
- **Fil rouge** : {1 phrase}
- **Hors périmètre** : {ce qui est volontairement écarté}

*(Si pertinent : 2 à 3 points clés issus des sources récentes, ex. mise à jour d'un programme officiel.)*

### Programme détaillé ({N} chapitres)

*(Grouper par grandes parties si le cours dépasse 8 chapitres. Chaque chapitre occupe sa propre ligne/puce — présenter un chapitre par ligne sans afficher d'identifiants internes `ch01-fig03` ni de détails techniques.)*

- **Chapitre 1 — {Titre}** : {notions clés} — *À la fin du chapitre : {objectif concret en 1 phrase}.*
- **Chapitre 2 — {Titre}** : {notions clés} — *À la fin du chapitre : {objectif concret en 1 phrase}.*

---
*(En coulisses : les sources vérifiées, le glossaire, le Contrat de cours détaillé et `course.json` sont prêts dans `RESOURCES.md`, `GLOSSARY.md`, `syllabus.md` et `course.json` — facultatifs si tu veux les consulter.)*

Est-ce que ce découpage et cette progression te conviennent, ou veux-tu modifier certains chapitres avant que je finalise le **Contrat de cours** pour le **Skill de production** ?
```

Une fois le programme approuvé (et `syllabus.md`, `GLOSSARY.md`, `course.json` mis à jour si des retouches ont été demandées), terminer systématiquement par la consigne de passation définie à l'étape 5 de `SKILL.md` : inviter l'utilisateur à ouvrir un **nouveau terminal** sur un **modèle plus léger** de son choix et afficher la commande exacte `/professor-write-it <course_dir>` prête à copier-coller.
