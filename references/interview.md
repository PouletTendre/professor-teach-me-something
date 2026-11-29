# Phase 1 — Entretien de cadrage (`grilling` pédagogique)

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
- **Cherche les faits toi-même** (fichiers locaux, outils disponibles, environnement) sans jamais demander à l'utilisateur ce que tu peux vérifier directement. Ne soumets à l'utilisateur que les *décisions* pédagogiques.

La session s'arrête quand la frontière est vide : aucune branche laissée dans le flou, rien de supposé en silence.

## Branches de l'arbre pédagogique à couvrir

1. **Mission concrète** : ce que l'utilisateur veut être capable de *faire* ou d'*expliquer* concrètement une fois le manuel terminé (éviter le vague « comprendre X », viser un résultat observable).
2. **Point de départ & analogies familières** : connaissances préalables, notions maîtrisées ou voisines sur lesquelles appuyer les premières intuitions.
3. **Profondeur & formalisme** : intuitif/conceptuel, appliqué/pratique, ou académique/formel (niveau attendu en mathématiques, preuves ou code).
4. **Ampleur & format du manuel** : nombre cible de chapitres, densité souhaitée (ex. leçons courtes et ciblées ou chapitres complets de 6–10 pages), présence d'exercices corrigés, de QCM de rappel actif et de fiches mémo.
5. **Langue, registre & fil rouge** : langue du cours (français par défaut), tutoiement ou vouvoiement, domaine d'exemples fil rouge privilégié tout au long des chapitres.
6. **Hors-périmètre explicite** : sujets voisins volontairement exclus pour protéger la progression et la zone proximale de développement.
7. **Communautés & sources** : souhait d'inclure des recommandations de communautés/lectures avancées ou préférence pour un livret autonome.

## Livrable : `MISSION.md`

Une fois l'arbre vidé et validé, écrire `<course_dir>/MISSION.md` en restant sous une page d'écran :

```markdown
# Mission : {Sujet}

## Pourquoi
{1 à 3 phrases. Le but concret poursuivi par l'utilisateur. Ce qui change dans son travail ou sa compréhension une fois le cours maîtrisé.}

## Critères de réussite
- {Une capacité observable et précise que l'utilisateur aura acquise}
- {Une autre capacité concrète}

## Contraintes
- {Niveau de départ, formalisme math/code, langue, registre, rythme, impression couleur sobre}

## Hors périmètre
- {Sujets connexes explicitement écartés pour préserver la progression}
```

**Critère de fin :** une fois la frontière de l'arbre vide, écrire `<course_dir>/MISSION.md` de façon concise et enchaîner **directement** sur la Phase 2 (le résumé de la mission sera confirmé en même temps que le programme chapitre par chapitre lors de l'unique validation).
