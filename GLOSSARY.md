# Professor — Domaine de conception et production de cours

Vocabulaire canonique du dépôt qui sépare la conception pédagogique d'un cours de sa fabrication en manuel imprimable.

## Langage

**Dossier de cours** :
Répertoire autonome qui porte l'intégralité du cycle de vie d'un cours, depuis le **Contrat de cours** jusqu'au **Manuel imprimable** final.
_À éviter_ : workspace, dossier de sortie, projet

**Contrat de cours** :
Ensemble validé dans le **Dossier de cours** qui fige la mission pédagogique, les sources primaires, le programme chapitre par chapitre et la terminologie du sujet avant toute rédaction.
_À éviter_ : brief, spec, plan brouillon

**Manuel imprimable** :
Livrable complet produit d'un seul tenant au format A4 pour la lecture hors écran, l'annotation au stylo et la révision sur papier.
_À éviter_ : leçon interactive, cours web, aperçu partiel

**Skill de cadrage** (`professor-teach-me-something`) :
Skill qui conduit l'entretien pédagogique, réunit les sources primaires et produit un **Contrat de cours** validé, puis transmet la main via le **Dossier de cours**.
_À éviter_ : générateur de cours, phase 1

**Skill de production** (`professor-write-it`) :
Skill indépendant qui consomme un **Contrat de cours** existant et fabrique en une passe l'intégralité du **Manuel imprimable**.
_À éviter_ : rédacteur, compilateur, phase 2

**Récapitulatif de chapitre** :
Mémoire courte produite à l'issue de chaque chapitre (notions posées, symboles, exemples utilisés et concepts à réactiver) que lisent les chapitres suivants et le contrôle de transitions.
_À éviter_ : résumé complet, synthèse longue

**Grille de révision espacée** :
Tableau imprimable inclus dans le **Manuel imprimable** qui planifie les retours sur chaque chapitre (`J+1`, `J+3`, `J+7`, `J+21`) à partir de la calibration de confiance de l'apprenant.
_À éviter_ : calendrier optionnel, to-do list

**Passe style** :
Relecture rédactionnelle ciblée sur la prose de chaque chapitre pour éliminer les tics d'écriture IA sans altérer la syntaxe LaTeX, les mathématiques ni les termes du glossaire.
_À éviter_ : réécriture complète, reformulation

**Annexe de synthèse entrelacée** :
Série de problèmes transversaux en fin de **Manuel imprimable** qui combinent les notions de plusieurs chapitres sans indiquer la méthode attendue, accompagnée de corrigés détaillés séparés.
_À éviter_ : examen final, QCM récapitulatif


