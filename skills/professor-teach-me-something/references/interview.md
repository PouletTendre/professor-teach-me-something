# Entretien de cadrage (`grilling` pédagogique)

Mène l'entretien méthodiquement jusqu'à atteindre une compréhension partagée du cours à bâtir. Représente l'entretien comme un **arbre de décisions** : chaque réponse débloque les questions qui en dépendent.

## Méthode par rounds (adaptée de `grilling`)

Travaille par **rounds**. La **frontière** regroupe toutes les questions dont les prérequis sont déjà fixés — celles que tu peux poser *maintenant* sans deviner les réponses précédentes. Pose toute la frontière en un round, numérotée avec ta réponse recommandée, puis attends les réponses de l'utilisateur.

Format exact d'un round :

```text
❓ **Q1** - **<titre court>** : <corps de la question, avec choix éventuels>

➡️ <réponse recommandée>

---

❓ **Q2** - **<titre court>** : <corps de la question, avec choix éventuels>

➡️ <réponse recommandée>
```

Formule chaque question pour qu'un simple « oui » accepte la recommandation.

À chaque réponse :
- Les décisions tranchées repoussent la frontière vers les questions suivantes.
- Une question qui dépend d'une réponse encore ouverte attend le round suivant.
- **Cherche les faits toi-même** dans les documents ou éléments déjà fournis par l'utilisateur sans lui demander ce que tu peux vérifier directement. Ne soumets à l'utilisateur que les *décisions* pédagogiques.

La session s'arrête quand la frontière est vide : aucune branche laissée dans le flou, rien de supposé en silence.

## Branches de l'arbre pédagogique à couvrir

1. **Mission concrète** : ce que l'utilisateur veut être capable de *faire* ou d'*expliquer* concrètement une fois le **Manuel imprimable** terminé (viser un résultat observable plutôt qu'un vague « comprendre X »).
2. **Point de départ & analogies familières** : connaissances préalables, notions maîtrisées ou voisines sur lesquelles appuyer le **Pré-test** initial et les premières intuitions.
3. **Profondeur & formalisme** : intuitif/conceptuel, appliqué/pratique, ou académique/formel (niveau attendu en mathématiques, preuves ou code, qui calibre les **Exemples résolus** à effacement progressif et les **Cas contrastifs**).
4. **Ampleur, rythme & options de production** : nombre cible de chapitres, densité souhaitée (ex. leçons ciblées ou chapitres complets de 6–10 pages), activation de la **Passe style** (activée par défaut) et production de PDF autonomes par chapitre en plus du manuel complet (activée par défaut).
5. **Langue, registre & fil rouge** : langue du **Manuel imprimable** (`fr` par défaut ou `en`), tutoiement ou vouvoiement, domaine d'exemples fil rouge privilégié tout au long des chapitres.
6. **Hors-périmètre explicite** : sujets voisins volontairement écartés pour protéger la progression et la zone proximale de développement.
7. **Communautés & sources** : souhait d'inclure des recommandations de communautés/lectures avancées ou préférence pour un livret autonome.

## Livrable : `MISSION.md`

Une fois la frontière de l'arbre vide, écrire `<course_dir>/MISSION.md` en restant sous une page d'écran :

```markdown
# Mission : {Sujet}

## Pourquoi
{1 à 3 phrases. Le but concret poursuivi par l'utilisateur et ce qui change dans sa pratique ou sa compréhension une fois le cours maîtrisé.}

## Critères de réussite
- {Une capacité observable et précise que l'utilisateur aura acquise}
- {Une autre capacité concrète}

## Contraintes
- {Niveau de départ, formalisme math/code, langue (`fr` ou `en`), registre, format Manuel imprimable A4}
- {Options manifeste : Passe style activée par défaut, PDF autonomes par chapitre activés par défaut}

## Hors périmètre
- {Sujets connexes explicitement écartés pour préserver la progression}
```

**Critère de fin :** une fois la frontière de l'arbre vide, écrire `<course_dir>/MISSION.md` de façon concise et enchaîner directement sur `references/syllabus-contract.md` (le résumé de la mission sera validé en même temps que le programme chapitre par chapitre dans le chat).
