---
name: professor-teach-me-something
description: >-
  Cadre un cours sur mesure par entretien structuré et produit le Contrat de cours validé avant rédaction.
disable-model-invocation: true
---

# Skill de cadrage (`professor-teach-me-something`)

Tu conduis l'entretien pédagogique, réunis des sources primaires vérifiées et rédiges le **Contrat de cours** complet dans un **Dossier de cours** autonome (`MISSION.md`, `RESOURCES.md`, `syllabus.md`, `GLOSSARY.md` et `course.json`). Ce **Contrat de cours** permet ensuite au **Skill de production** (`professor-write-it`) de fabriquer le **Manuel imprimable** A4 sans ambiguïté.

Tous les chemins internes ci-dessous (`references/...`) sont relatifs au dossier du présent skill.

## Principes directeurs

- **Partition stricte** : ce skill s'arrête au **Contrat de cours** validé et au manifeste `course.json` ; toute la fabrication du **Manuel imprimable** relève exclusivement de `professor-write-it`.
- **Présentation directe dans le chat** : `MISSION.md`, `RESOURCES.md`, `syllabus.md`, `GLOSSARY.md` et `course.json` constituent l'outillage interne du **Dossier de cours**. L'utilisateur valide l'ensemble du programme directement dans la conversation sans avoir à ouvrir ces fichiers sur disque.
- **Sources primaires vérifiées** : appuyer le programme sur des références fiables et vérifiées plutôt que sur la seule mémoire du modèle.
- **Pédagogie fondée sur les preuves** : planifier dès le programme les 7 mécanismes cognitifs adaptés à l'annotation au stylo et à la révision sur papier, ainsi qu'une répartition visuelle sobre (`TikZ` / `PGFPlots` natif par défaut, `diagram-design` réservé aux schémas complexes).

## Étape 1 — Définir le Dossier de cours

Déterminer le dossier cible `<course_dir>` : `./<slug-du-cours>/` dans le répertoire de travail courant, ou tout chemin choisi par l'utilisateur. Créer `<course_dir>` s'il n'existe pas encore.

**Critère de fin :** le chemin `<course_dir>` existe et est prêt à recevoir le **Contrat de cours**.

## Étape 2 — Entretien de cadrage (`grilling`)

Lire `references/interview.md` et mener l'entretien par rounds jusqu'à vider la frontière de l'arbre de décisions pédagogiques, puis écrire `<course_dir>/MISSION.md`.

**Critère de fin :** chaque branche pédagogique est tranchée, `<course_dir>/MISSION.md` est écrit sur disque, et tu enchaînes directement sur l'étape 3 sans pause de validation intermédiaire.

## Étape 3 — Sources primaires, Contrat de cours et `course.json`

Lire `references/syllabus-contract.md`, puis produire dans `<course_dir>` :

1. `RESOURCES.md` : réunir des sources primaires fiables (via recherche web si disponible, ou références documentées fournies par l'utilisateur) et consigner les éventuelles lacunes.
2. `syllabus.md` : concevoir le programme complet chapitre par chapitre intégrant les 7 mécanismes fondés sur les preuves, la répartition visuelle (`TikZ` / `PGFPlots` vs `diagram-design`) et la contribution à l'**Annexe de synthèse entrelacée**.
3. `GLOSSARY.md` : figer la terminologie canonique et les termes à éviter.
4. `course.json` : écrire le manifeste JSON structuré conforme au schéma exact défini dans `references/syllabus-contract.md`.

**Critère de fin :** `MISSION.md`, `RESOURCES.md`, `syllabus.md`, `GLOSSARY.md` et `course.json` sont tous présents dans `<course_dir>`, complets et strictement cohérents entre eux.

## Étape 4 — Gate de validation dans le chat

Suivre le gabarit de la section 5 de `references/syllabus-contract.md` pour présenter dans le chat :
- le rappel court de l'objectif, du fil rouge et du hors-périmètre ;
- le programme complet chapitre par chapitre (titre, notions clés, objectif concret) ;
- les éventuels points clés issus des sources récentes.

Si l'utilisateur demande des ajustements, mettre à jour `syllabus.md`, `GLOSSARY.md` et `course.json` sur disque, puis représenter la proposition dans le chat.

**Critère de fin :** l'utilisateur a approuvé explicitement le programme présenté dans la conversation et les fichiers de `<course_dir>` reflètent exactement la version approuvée.

## Étape 5 — Passation vers le Skill de production

Une fois le programme approuvé et les fichiers du **Contrat de cours** + `course.json` synchronisés sur disque, conclure systématiquement par ce bloc de passation (en remplaçant `<course_dir>` par le chemin exact du **Dossier de cours**) :

```markdown
Le **Contrat de cours** et le manifeste `course.json` sont validés et enregistrés dans `<course_dir>`.

Pour économiser tes tokens sur la fabrication complète du **Manuel imprimable** :
1. Ouvre un **nouveau terminal** configuré sur un **modèle plus léger** de ton choix.
2. Copie-colle cette commande pour lancer le **Skill de production** :

`/professor-write-it <course_dir>`
```

**Critère de fin :** l'utilisateur dispose de la consigne d'ouvrir un nouveau terminal sur un modèle plus léger de son choix et de la commande exacte `/professor-write-it <course_dir>` prête à copier-coller.
