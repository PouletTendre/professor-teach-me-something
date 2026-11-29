# Passe style : Calibration de voix, réécriture autonome et protection LaTeX

Cette étape s'applique en **File mode** via le skill `humanizer` s'il est disponible, ou via la procédure autonome ci-dessous s'il ne l'est pas, sur chaque `chapters/ch{NN}-*.tex` et `solutions/ch{NN}-*-sol.tex`.

## 1. Règles strictes de préservation LaTeX

Modifier **uniquement la prose** lue par l'étudiant (paragraphes, transitions, textes dans les boîtes pédagogiques, légendes `\caption{...}`, énoncés et corrigés).

Laisser strictement intacts :
- Toutes les commandes et macros LaTeX (`\chapter`, `\section`, `\subsection`, `\label`, `\ref`, `\eqref`, `\includegraphics`, `\caption`, `\cite`, `\textbf`, `\emph`, `\item`, `\begin{...}`, `\end{...}`).
- Tout le contenu mathématique (`$...$`, `$$...$$`, `\[...\]`, `align`, `equation`, `gather`, `cases`).
- Tous les blocs de code (`lstlisting`, `verbatim`, `\texttt{...}`) et chemins de fichiers.
- Tous les tableaux structurels (`tabular`, `booktabs`) sauf pour clarifier le texte d'une cellule sans casser les `&` ni les `\\`.
- L'équilibre exact des accolades `{ }` et des paires `\begin{...}` / `\end{...}`.
- Les termes canoniques définis dans `GLOSSARY.md` (ne jamais introduire un terme de la liste `_À éviter_`).

## 2. Échantillon de voix cible (manuel pédagogique sobre et vivant)

Utiliser cet extrait comme référence de rythme, de clarté et de ton naturel pour la passe `humanizer` :

> Quand on découvre les index d'une base de données, la première intuition est souvent trompeuse : on imagine une sorte de table des matières ajoutée gratuitement à côté des données. En réalité, chaque index est une structure séparée qu'il faut maintenir à chaque écriture. Lire devient rapide, écrire coûte un peu plus cher.
>
> Prenons un exemple simple. Supposez une table de deux millions de clients sur laquelle vous cherchez `dupont@exemple.fr`. Sans index, le moteur parcourt les pages une par une jusqu'à trouver la bonne ligne, ou jusqu'au bout si l'adresse n'existe pas. Avec un index B-Tree sur la colonne email, le même moteur descend trois ou quatre niveaux d'arbre et pointe directement vers la page disque. L'écart passe de plusieurs secondes à moins d'une milliseconde.
>
> Cette asymétrie explique presque toutes les erreurs de débutant. Ajouter un index accélère la requête qui vous bloque aujourd'hui, alors on en ajoute un deuxième, puis dix. Au bout de six mois, les insertions ralentissent sans raison apparente parce que chaque nouvelle ligne oblige à rééquilibrer dix arbres différents. Un bon schéma ne cherche pas à tout indexer : il choisit les quelques chemins de lecture critiques et accepte le compromis sur le reste.

## 3. Points de vigilance en français

Traquer et corriger les tics IA fréquents en français :
- Antithèses gratuites : *« Ce n'est pas X, mais Y »*, *« Il ne s'agit pas seulement de..., mais bien de... »*.
- Ouvertures théâtrales : *« Plongeons dans... »*, *« Explorons maintenant... »*, *« Voici ce qu'il faut retenir : »*, *« C'est là que la magie opère »*.
- Conclusions sentencieuses d'une ligne après chaque bloc (*« C'est toute la différence entre X et Y. »*, *« Et c'est précisément ce qui change tout. »*).
- Triades forcées systématiques (*« clair, robuste et évolutif »*) et tirets cadratins abusifs.
- Gras systématique en tête de chaque puce lorsque la phrase se suffit à elle-même.

## 4. Procédure autonome (si le skill `humanizer` n'est pas installé)

Exécuter cette passe en 4 étapes sur chaque fichier `.tex` :

1. **Repérer les tics** : lire tout le fichier et marquer les 6 familles suivantes :
   - *Mise en scène* : antithèses « non pas X mais Y », chutes sentencieuses d'une ligne qui répètent le paragraphe précédent, aphorismes creux (*« au cœur du problème »*), annonces théâtrales (*« explorons maintenant »*), réfutations d'objections imaginaires (*« on pourrait être tenté de... »*).
   - *Rythme mécanique* : triades automatiques, tirets cadratins à répétition, phrases de même longueur.
   - *Inflation* : adjectifs grandiloquents (*crucial, fondamental, révolutionnaire*) sur des faits ordinaires.
   - *Formatage mécanique* : **Mot-clé :** en gras devant chaque item de liste sans nécessité.
   - *Restes conversationnels* : tics d'assistant (*« Bien sûr »*, *« N'hésitez pas à... »*).
   - *Mauvais lecteur* : ré-expliquer ce que les chapitres précédents ont déjà posé.
2. **Réécrire sans inventer ni perdre de fond** : aller droit au fait, varier la longueur des phrases (alterner phrases courtes et développées) et garder chaque fait, chiffre, exemple et citation exact.
3. **Relire à voix haute (mentalement)** : vérifier que le texte sonne comme l'échantillon de la section 2 et qu'aucune antithèse ou chute mécanique ne subsiste.
4. **Vérifier l'intégrité LaTeX** : contrôler l'équilibre des accolades `{ }`, des paires `\begin{...}` / `\end{...}` et la présence intacte de tous les `\label`, `\ref`, `\includegraphics` et blocs mathématiques.
