# Phase 2 — Sources primaires, Programme contractuel et Glossaire

Avant de rédiger le moindre paragraphe de cours, figer trois artefacts de référence à la racine de `<course_dir>` : `RESOURCES.md`, `syllabus.md` et `GLOSSARY.md`.

---

## 1. `RESOURCES.md` — Sources primaires vérifiées

Ne jamais s'appuyer uniquement sur la mémoire paramétrique du modèle. Réunir des sources fiables (livres de référence, documentations officielles, articles scientifiques, cours universitaires reconnus) et écarter les contenus superficiels ou promotionnels.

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

## 2. `syllabus.md` — Programme et contrat de chapitre

Le programme empêche le cours monolithique et évite que les chapitres ne se répètent ou ne divulguent trop tôt les notions futures.

### Structure obligatoire

```markdown
# Programme : {Sujet}

## Vue d'ensemble de la progression
{Paragraphe expliquant l'arc pédagogique du chapitre 1 au dernier chapitre : comment chaque palier prépare le suivant.}

## Fil rouge
{Exemple ou système réel qui traverse plusieurs chapitres.}

---

## Chapitre {N} : {Titre}
- **Slug** : `ch{NN}-{slug}`
- **Prérequis acquis** : {Notions supposées connues issues des chapitres 1..N-1 — interdiction de les ré-expliquer}
- **Objectifs opérationnels** : {Ce que le lecteur saura faire/expliquer en fin de chapitre}
- **Notions nouvelles (3 à 5 max)** :
  1. {Notion 1}
  2. {Notion 2}
- **Hors périmètre (réservé pour plus tard)** : {Ce qui appartient aux chapitres suivants}
- **Exemples & ancrage concret** : {Cas choisis pour ce chapitre}
- **Plan visuel (`diagram-design` / `tikz`)** :
  *(Aucun plafond de nombre : prévoir autant de schémas que nécessaire pour rendre chaque mécanisme limpide.)*
  - `ch{NN}-fig01` — {Rôle pédagogique} (type : `{type-diagram-design}`, taille : `doc-standard` | `doc-wide`)
  - `ch{NN}-fig02` — ...
- **Exercices (Skills)** : {Rappel actif, mise en pratique, et à partir du Ch2 au moins 1 exercice entrelacé réutilisant un chapitre antérieur}
- **Fiche mémo** : {Éléments clés à condenser sur la fiche de synthèse du chapitre}
- **Ressource primaire recommandée** : {1 référence issue de `RESOURCES.md`}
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

## 4. `recaps/ch{NN}-recap.md` — Mémoire séquentielle inter-chapitres

À la fin de sa rédaction, chaque chapitre produit un fichier court (10 à 15 lignes max) dans `recaps/` que le chapitre suivant lit obligatoirement :

```markdown
# Récapitulatif Chapitre {N} : {Titre}
- **Notions enseignées** : ...
- **Notions & symboles introduits** : (ex. $E = mc^2$, notation $f_\theta$)
- **Exemples et analogies déjà utilisés** : (ne pas les répéter à l'identique)
- **Concepts à réactiver dans les prochains chapitres** : (pour les exercices espacés/entrelacés)
- **Nouveaux termes ajoutés à `GLOSSARY.md`** : ...
```

---

## 5. Présentation du programme dans le chat (Gate de validation)

L'utilisateur valide ce qu'il lit **dans la conversation**, sans jamais avoir à ouvrir les fichiers internes. Présenter le programme selon ce gabarit lisible :

```markdown
Voici la proposition de programme pour **{Sujet}** :

- **Objectif** : {1 phrase}
- **Fil rouge** : {1 phrase}
- **Hors périmètre** : {ce qui est volontairement écarté}

*(Si pertinent : 2 à 3 points clés issus des sources récentes, ex. mise à jour d'un programme officiel.)*

### Programme détaillé ({N} chapitres)

*(Grouper par grandes parties si le cours dépasse 8 chapitres. Chaque chapitre a sa propre ligne/puce — ne jamais tasser plusieurs chapitres sur une même ligne, ni afficher d'identifiants internes `ch01-fig03`, de termes du glossaire ou de logs d'initialisation de dossiers.)*

- **Chapitre 1 — {Titre}** : {notions clés} — *À la fin du chapitre : {objectif concret en 1 phrase}.*
- **Chapitre 2 — {Titre}** : {notions clés} — *À la fin du chapitre : {objectif concret en 1 phrase}.*
...

---
*(En coulisses : les sources vérifiées, le glossaire et le plan détaillé des schémas sont prêts dans `RESOURCES.md`, `GLOSSARY.md` et `syllabus.md` — facultatifs si tu veux les consulter.)*

Est-ce que ce découpage et cette progression te conviennent, ou veux-tu modifier/déplacer des chapitres avant que je lance la rédaction complète ?
```
