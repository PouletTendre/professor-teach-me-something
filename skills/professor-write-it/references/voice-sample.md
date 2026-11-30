# Passe style : Calibration de voix, procédure autonome et protection LaTeX

Lorsque `style_pass` vaut `true` (valeur par défaut de `course.json`, désactivable à la demande), cette passe s'applique en **File mode** via le skill `humanizer` s'il est disponible, ou via la procédure autonome en 4 étapes ci-dessous s'il ne l'est pas, sur :
- chaque chapitre `chapters/ch{NN}-{slug}.tex` ;
- chaque fichier de corrigés `solutions/ch{NN}-{slug}-sol.tex` ;
- l'**Annexe de synthèse entrelacée** `appendix-synthesis.tex` et ses corrigés `solutions/synthesis-sol.tex`.

## 1. Règles strictes de préservation LaTeX et glossaire

Modifier **uniquement la prose** lue par l'apprenant (paragraphes, transitions, textes dans les boîtes pédagogiques, légendes `\caption{...}`, énoncés et corrigés).

Laisser strictement intacts :
- Toutes les commandes et macros LaTeX (`\chapter`, `\section`, `\subsection`, `\label`, `\ref`, `\eqref`, `\includegraphics`, `\caption`, `\cite`, `\textbf`, `\emph`, `\item`, `\writezone`, `\blankline`, `\contrastpair`, `\metacogcheck`, `\begin{...}`, `\end{...}`).
- Tout le contenu mathématique (`$...$`, `$$...$$`, `\[...\]`, `align`, `equation`, `gather`, `cases`).
- Tous les blocs de code (`lstlisting`, `verbatim`, `\texttt{...}`) et chemins de fichiers.
- Tous les tableaux structurels (`tabular`, `booktabs`) sauf pour alléger le libellé d'une cellule sans casser les `&` ni les `\\`.
- L'équilibre exact des accolades `{ }` et des paires `\begin{...}` / `\end{...}`.
- Les termes canoniques définis dans `GLOSSARY.md` (ne jamais introduire un terme de la liste `_À éviter_`).

## 2. Échantillon de voix cible (manuel pédagogique sobre et vivant)

Utiliser cet extrait comme référence de rythme, de clarté et de ton naturel pour la passe `humanizer` (ou adapter le même registre sobre, concret et direct lorsque `language == "en"`) :

> Quand on découvre les index d'une base de données, la première intuition est souvent trompeuse : on imagine une sorte de table des matières ajoutée gratuitement à côté des données. En réalité, chaque index est une structure séparée qu'il faut maintenir à chaque écriture. Lire devient rapide, écrire coûte un peu plus cher.
>
> Prenons un exemple simple. Supposez une table de deux millions de clients sur laquelle vous cherchez `dupont@exemple.fr`. Sans index, le moteur parcourt les pages une par une jusqu'à trouver la bonne ligne, ou jusqu'au bout si l'adresse n'existe pas. Avec un index B-Tree sur la colonne email, le même moteur descend trois ou quatre niveaux d'arbre et pointe directement vers la page disque. L'écart passe de plusieurs secondes à moins d'une milliseconde.
>
> Cette asymétrie explique presque toutes les erreurs de débutant. Ajouter un index accélère la requête qui vous bloque aujourd'hui, alors on en ajoute un deuxième, puis dix. Au bout de six mois, les insertions ralentissent sans raison apparente parce que chaque nouvelle ligne oblige à rééquilibrer dix arbres différents. Un bon schéma ne cherche pas à tout indexer : il choisit les quelques chemins de lecture critiques et accepte le compromis sur le reste.

## 3. Tics d'écriture à éliminer

- Antithèses gratuites (*« Ce n'est pas X, mais Y »*, *« Not X, but Y »*).
- Ouvertures théâtrales (*« Plongeons dans... »*, *« Explorons maintenant... »*, *« Let's dive into... »*).
- Conclusions sentencieuses d'une ligne après chaque bloc (*« Et c'est précisément ce qui change tout. »*).
- Triades forcées systématiques (*« clair, robuste et évolutif »*) et tirets cadratins abusifs.
- Gras systématique en tête de chaque puce quand la phrase se suffit à elle-même.

## 4. Procédure autonome en 4 étapes (si `humanizer` est absent)

Exécuter cette passe dans l'ordre sur chaque fichier `.tex` ciblé :

1. **Repérer les tics** : lire l'intégralité du fichier et relever les 6 familles suivantes :
   - *Mise en scène* : antithèses « non pas X mais Y », chutes sentencieuses redondantes, aphorismes creux, annonces théâtrales, réfutations d'objections imaginaires.
   - *Rythme mécanique* : triades automatiques, tirets cadratins répétitifs, phrases toutes calibrées à la même longueur.
   - *Inflation* : adjectifs grandiloquents (*crucial, fondamental, révolutionnaire*) sur des faits ordinaires.
   - *Formatage mécanique* : **Mot-clé :** en gras devant chaque item sans utilité.
   - *Restes conversationnels* : tics d'assistant (*« Bien sûr »*, *« N'hésitez pas à... »*).
   - *Mauvais lecteur* : ré-expliquer une notion déjà posée dans les chapitres antérieurs.
2. **Réécrire sans inventer ni perdre de fond** : aller droit au fait, varier la longueur des phrases et préserver chaque chiffre, exemple, symbole, équation et terme de `GLOSSARY.md`.
3. **Relire à voix haute (mentalement)** : vérifier que la prose sonne comme l'échantillon de la section 2 et qu'aucun tic résiduel ne subsiste.
4. **Vérifier l'intégrité LaTeX** : contrôler l'équilibre des accolades `{ }`, des paires `\begin{...}` / `\end{...}` et la conservation intacte de tous les `\label`, `\ref`, `\includegraphics`, macros pédagogiques et blocs mathématiques.
