# Fiches de rédaction — `report/rapport_human.tex`

Une fiche par encadré orange `[ID]` du squelette. Chaque fiche dit **quoi couvrir**, **où trouver l'information** (notebook, section, cellule, figure), les **chiffres clés** (tous vérifiés dans les sorties des notebooks pendant la session) et les **pièges**.

*Document de travail (en français, ne pas mettre dans le zip). Le rapport, lui, doit être en anglais.*

## Mode d'emploi

- **Repérer une cellule** : les numéros `[n]` comptent les cellules d'un notebook à partir de 0 (cellules texte comprises). Le plus simple est de chercher le **titre de section** indiqué (Ctrl+F dans Jupyter/VS Code).
- **Notebooks** : `Classification.ipynb` (semaine 2), `Experiments.ipynb` (semaine 3), `Final_Analysis.ipynb` (semaine 4), tous dans `notebooks/`. Chaque section se termine par un paragraphe « Reading » qui résume le résultat : c'est la meilleure source d'idées, mais reformule avec tes mots.
- **Chiffres de l'audit** (validation temporelle, doublons, robustas…) : ils viennent de scripts de vérification, **pas encore d'un notebook**. Le rapport affirme que chaque chiffre vient du code : avant de les citer, il faut ajouter ces contrôles dans un notebook (je peux le faire).
- **Version IA de référence** : `report/neurips_2026.tex` contient une rédaction complète de chaque section. Ne la paraphrase pas : la grille pénalise le « texte LLM non édité », et à l'oral tu dois pouvoir tout justifier. Sers-t'en seulement pour vérifier que tu n'as rien oublié.
- **Style conseillé** : phrases courtes, un chiffre = une source, toujours un renvoi (`Figure~\ref{...}`, `Table~\ref{...}`), dire ce qu'on n'a **pas** vérifié.
- **Avant le rendu** : plus aucun `\afaire` (chercher la chaîne dans le fichier), puis renommer le PDF en `Report_Group_XX.pdf`.

### Figures déjà insérées et cellule qui les produit

| Figure (`report/figures/`) | Label LaTeX | Produite par |
|---|---|---|
| `model_comparison.pdf` | `fig:comparison` | `Experiments` [37], section 7 |
| `oof_confusion_final.pdf` | `fig:oof` | `Final_Analysis` [10], section « Data, split and models » |
| `test_confusion.pdf` | `fig:test` | `Experiments` [49], section 10 |
| `permutation_importance.pdf` | `fig:importance` | `Experiments` [52], section 11 |
| `boundary_errors.pdf` | `fig:boundary` | `Final_Analysis` [13], section 1 |
| `calibration.pdf` | `fig:calibration` | `Final_Analysis` [25], section 4 |
| `commercial_pr.pdf` | `fig:pr` | `Final_Analysis` [28], section 5 |
| `gain_curves.pdf` | `fig:gain` | `Final_Analysis` [31], section 6 |
| `oof_confusion.pdf` | *(non utilisée)* | `Experiments` [39] — forêt `max_depth=None` de la semaine 3, **pas** le modèle final |

Tableaux déjà remplis : `tab:features`, `tab:baseline`, `tab:models`, `tab:countries` (sortie de `Final_Analysis` [16]), `tab:plan`.

---

## Résumé et introduction

### [R0] Résumé
- **À couvrir** : problème (prédire la classe avant dégustation) ; données (1337 lots CQI, 2010–2018) ; protocole (macro F1, pipeline sans fuite, CV imbriquée, test utilisé une fois) ; résultat ; une phrase sur les erreurs ; une phrase sur l'usage en entreprise.
- **Où trouver** : conclusions de chaque notebook (`Experiments` [54], `Final_Analysis` [36]).
- **Chiffres clés** : forêt 0,54 ± 0,05 en CV contre 0,46 ± 0,03 pour le baseline ; test 0,63 (IC 95 % [0,55 ; 0,71]) ; p ≈ 3·10⁻⁵ (test corrigé) ; en goûtant les 20 % de lots les mieux classés on trouve ≈ 60 % des `Exemplary`.
- **Attention** : à écrire **en dernier** ; 150–200 mots ; pas de chiffre absent du corps du rapport.

### [I1] Contexte
- **À couvrir** : torréfacteurs et coffee shops achètent du café vert avant de le goûter ; la note officielle vient d'une séance de dégustation (cupping) par des dégustateurs certifiés, ce qui coûte du temps ; intérêt de prédire à partir de données connues avant la dégustation.
- **Où trouver** : rien dans le code ; ta propre motivation (ton paragraphe de la semaine 1, commit `ae694f6`, mérite d'être repris).
- **Attention** : pas de chiffres de marché inventés (prix, volumes) sans source.

### [I2] Question et lien avec la majeure
- **À couvrir** : la question en une phrase ; pourquoi c'est un problème Data & IA (transformer une question métier en problème mesurable, comparer à une référence, comprendre les erreurs avant usage).
- **Où trouver** : `Classification` [0]–[9] pour la cible ; ton idée de départ.

### [I3] Contributions
- **À couvrir** : 3–4 points avec renvoi de section : pipeline + baseline (§3) ; comparaison de 17 modèles en CV imbriquée + test significatif (§4) ; analyse d'erreurs (§5) ; vue entreprise + app (§6).
- **Attention** : « 17 modèles » = 17 lignes du Tableau `tab:models` (dummy et baseline compris).

### [I4] Où est le code
- **À couvrir** : les 3 notebooks et leur rôle, `app/app.py`, figures en style SciencePlots.
- **Où trouver** : `README.md` (tableau « Contents »).

---

## Dataset

### [D1] Source et structure
- **À couvrir** : lien Kaggle ; 1337 lots certifiés CQI, gradés 2010–2018 ; deux fichiers (production / évaluations sensorielles) joints sur `lot_id` ; quelles colonnes dans chaque fichier.
- **Où trouver** : `Classification` [3]–[5] (téléchargement, `merge`, `describe`, liste des colonnes).
- **Chiffres clés** : 1337 lots ; `grading_year` de 2010 à 2018.
- **Attention** : le jeu Kaggle est dérivé du dépôt GitHub jldbc (extraction 2018) — à citer si tu en parles.

### [D2] Échelle de qualité
- **À couvrir** : 4 classes (Commercial < 80, Specialty 80–84, Exemplary 85–89, Presidential ≥ 90) ; les classes du milieu ne couvrent que 5 points, donc des lots à 79,9 et 80,1 ont des étiquettes différentes.
- **Où trouver** : `Classification` [7]–[8] (valeurs et effectifs).
- **Chiffres clés** : 1046 Specialty, 185 Commercial, 105 Exemplary, 1 Presidential.
- **Attention** : l'ancienne phrase « 4 over 5 classes are in the 80 to 90 range » était fausse.

### [D3] Pourquoi ce dataset
- **À couvrir** : cible définie par des experts ; mélange numérique/catégoriel ; vrais problèmes de qualité de données ; assez petit pour la CV imbriquée.
- **Attention** : ne pas réutiliser l'argument « 10/10 usability score » (non pertinent, retiré).

### [D4] Limites
- **À couvrir** : petit et déséquilibré ; biais de sélection (seulement les lots envoyés au CQI) ; valeurs fausses (altitudes en pieds, humidité de 2 % ou 28 %) ; pays mal étiquetés ; robustas mélangés.
- **Où trouver** : `Classification` [21]–[27] (aberrants altitude/humidité, avec la liste des lots) ; audit `docs/AUDIT_ET_PISTES.md`, points P1 et L14.
- **Chiffres clés** : altitude max 3850 m (trois lots à exactement 3280, soit 1000 m en pieds) ; 10 lots « United States » avec des régions d'autres pays (6 × Antioquia, en Colombie) ; **28 robustas** (Inde 13, Ouganda 10, États-Unis 2, Équateur 2, Vietnam 1), notés sur un autre formulaire.
- **Attention** : les chiffres « pays faux » et « robustas » viennent de l'audit, pas encore d'un notebook.

---

## Problème et baseline

### [P1] Tâche et cible
- **À couvrir** : classification supervisée à 3 classes ; fusion de Presidential (1 lot) dans Exemplary ; répartition ; un modèle qui répond toujours Specialty a déjà 78 % d'accuracy.
- **Où trouver** : `Classification` section « Target » [32]–[33] ; figure de distribution [42].
- **Chiffres clés** : Specialty 1046 (78 %), Commercial 185 (14 %), Exemplary 106 (8 %).

### [P2] Choix des variables
- **À couvrir** : la cible vient de `total_cup_points`, qui est la somme des 10 notes sensorielles → les exclure (fuite) ; les notes ne sont pas connues avant dégustation ; exclusion de `lot_id`, `farm_name`, `producer`.
- **Où trouver** : `Classification` section « Feature selection » [34]–[35] (vérification de la somme et `assert` sur les colonnes).
- **Chiffres clés** : |somme − total| ≤ 0,03 pour 1333/1337 lots (max 0,50).
- **Attention** : `farm_name`/`producer` sont exclus comme variables, mais l'audit montre qu'ils devraient servir à **grouper** les lots dans la validation (voir X2).

### [P3] Nettoyage
- **À couvrir** : altitude > 2800 m → manquante ; humidité hors 5–15 % → manquante ; `harvest_year` en texte libre → première année à 4 chiffres ; on garde les lots avec des manquants car le manquant est informatif.
- **Où trouver** : `Classification` [20]–[31] ; tableau des manquants par classe [46].
- **Chiffres clés** : 12 altitudes, 31 humidités corrigées ; manquants : altitude 269, `color` 270, humidité 279 ; `color` manque pour 40 % des Exemplary contre 19 % des Specialty (train).
- **Attention** : la section 5 du rapport montre que ce signal est surtout un artefact de l'année (A3) — annonce-le.

### [P4] Premières observations (train seulement)
- **À couvrir** : altitude = signal le plus clair ; défauts plus nombreux chez Commercial ; pays très informatif ; humidité et années faibles.
- **Où trouver** : `Classification` section « Feature analysis » [41]–[49] (boxplots [44], parts par pays [48]).
- **Chiffres clés** : altitude médiane ≈ 1250 m (Commercial), 1350 m (Specialty), 1630 m (Exemplary) ; défauts cat. 2 médiane 4 contre 2 ; Éthiopie 54 % Exemplary ; Mexique 30 % Commercial.

### [P5] Sortie et évaluation
- **À couvrir** : sortie = classe + une probabilité par classe ; macro F1 et pourquoi ; rappel `Commercial` (erreur la plus coûteuse pour un acheteur) ; balanced accuracy, précision/rappel par classe ; objectif mesurable.
- **Où trouver** : `Classification` [52] et [55] (définition des scorers) ; `Experiments` [6].
- **Chiffres clés** : objectif CV macro F1 ≥ 0,55.
- **Attention** : c'est cette partie qui avait été effacée par un commit (`0628ba6`) — elle doit exister, car §4 y renvoie.

### [B1] Baselines
- **À couvrir** : dummy (`most_frequent`) = score minimum ; régression logistique `class_weight="balanced"` = simple, rapide, interprétable, les poids empêchent d'ignorer les classes rares.
- **Où trouver** : `Classification` section « Baseline models » [52]–[53].

### [B2] Préprocessing
- **À couvrir** : numérique → médiane + indicateur de manquant + standardisation ; catégoriel → « Unknown » + one-hot, catégories de moins de 10 lots regroupées ; nombre de colonnes.
- **Où trouver** : `Classification` section « Preprocessing pipeline » [50]–[51] (sortie : 1069 × 72).
- **Chiffres clés** : 72 colonnes ; `region` a 356 valeurs.
- **Attention** : savoir expliquer à l'oral `handle_unknown="infrequent_if_exist"` (une catégorie jamais vue va dans le groupe « infrequent »).

### [B3] Découpage
- **À couvrir** : 20 % de test (268 lots) utilisé une fois ; CV stratifiée à 5 plis sur 1069 lots ; pas de jeu de validation séparé (trop petit) ; pipeline réajusté à chaque pli → pas de fuite.
- **Où trouver** : `Classification` [36]–[38] et [54]–[55].
- **Chiffres clés** : test = 37 Commercial, 210 Specialty, 21 Exemplary.

### [B4] Lecture des résultats baseline
- **À couvrir** : le dummy a 78 % d'accuracy mais ne trouve aucun lot rare ; la régression logistique trouve beaucoup de lots rares mais envoie la moitié des Specialty ailleurs ; score à battre.
- **Où trouver** : `Classification` [55] (CV) et [57] (test) ; Tableau `tab:baseline`.
- **Chiffres clés** : LR CV macro F1 0,457 ± 0,028, accuracy 0,540, rappel Commercial 0,635 ± 0,049 ; test 0,515, rappels Commercial 0,78 et Exemplary 0,67.

---

## Expériences

### [E1] Protocole
- **À couvrir** : train uniquement, mêmes plis que la baseline ; tout ce qui s'ajuste est dans le pipeline ; pourquoi la CV imbriquée (le meilleur score d'une grid search est optimiste) ; les scores du tableau sont ceux des plis externes.
- **Où trouver** : `Experiments` section « Evaluation protocol » [6]–[7] (fonctions `make_model`, `evaluate`).
- **Attention** : savoir dessiner la CV imbriquée au tableau (boucle externe 5 plis, grid search interne 5 plis).

### [E2] Modèles testés
- **À couvrir** : 6 groupes — LR réglée ; arbres (arbre, forêt, gradient boosting) ; SVM et k-NN ; SMOTE vs poids de classe ; sélection de variables filtre/wrapper/embedded (Cheng 2024) ; ensembles (bagging, vote, stacking).
- **Où trouver** : `Experiments` sections 1 à 6 ([10]–[34]), chacune commence par une description des hyperparamètres.
- **Attention** : vote et stacking utilisent les hyperparamètres par défaut (pour ne pas réutiliser les grid searches) — à dire.

### [E3] Ce qui marche, ce qui ne marche pas
- **À couvrir** : seules les forêts battent nettement le baseline ; les 4 meilleurs modèles sont à moins de 0,01 l'un de l'autre (bruit ≈ 0,05) ; LR réglée = même score (limite du modèle linéaire) ; sélection de variables inutile ; SMOTE = même score avec des lots irréalistes ; arbre seul et bagging : accuracy élevée mais peu de Commercial trouvés ; stacking revient au niveau de la LR.
- **Où trouver** : paragraphes « Reading » des sections 1 à 7 d'`Experiments` ([12], [17], [21], [25], [30], [34], [40]) ; Tableau `tab:models` ; Figure `fig:comparison`.
- **Chiffres clés** : LR réglée choisit C = 0,1 + L2 presque toujours ; bagging accuracy 0,77 mais rappel Commercial 0,22.

### [E4] Significativité
- **À couvrir** : pourquoi un t-test classique est trop optimiste (plis non indépendants) ; test corrigé de Nadeau–Bengio sur CV 5 plis répétée 10 fois ; hypothèse de normalité vérifiée par Shapiro–Wilk ; test de repli (Wilcoxon) ; comparaison avec le test naïf.
- **Où trouver** : `Experiments` section 8 [41]–[43] (formule dans le texte [41], sorties [42]).
- **Chiffres clés** : différence 0,093, IC corrigé [0,053 ; 0,134], p = 2,9·10⁻⁵ ; Shapiro p = 0,39 ; Wilcoxon p = 0,002 ; test naïf p ≈ 4·10⁻²².
- **Attention** : question d'oral probable (« qu'est-ce qu'une p-value ? pourquoi corriger ? »). Le test utilise la forêt `max_depth=None`, pas exactement le modèle final (dit dans le notebook [43]).

### [E5] Modèle final
- **À couvrir** : pourquoi la forêt avec poids de classe (à égalité avec les meilleurs, un seul modèle, pas de données synthétiques, gain significatif) ; hyperparamètres choisis.
- **Où trouver** : `Experiments` section 10 [47]–[48] ; coût et interprétabilité section 9 [44]–[46].
- **Chiffres clés** : `max_depth=10`, `min_samples_leaf=1` ; taille ≈ 15 Mo (contre 18 ko pour la LR).

### [E6] D'où vient le gain
- **À couvrir** : classe par classe avec le **modèle final** : même nombre de Commercial trouvés mais beaucoup moins de fausses alertes ; Specialty beaucoup mieux reconnus ; Exemplary : moins trouvés mais alertes plus justes ; moins de confusions entre extrêmes.
- **Où trouver** : `Final_Analysis` [8] (rapports de classification out-of-fold) et [10] (matrices + comptages) ; Figure `fig:oof`.
- **Chiffres clés** : 94 des 148 Commercial trouvés par les deux modèles ; 258 lots signalés par la forêt contre 331 (précision 0,36 contre 0,28) ; F1 Specialty 0,78 contre 0,64 (rappel 0,71 contre 0,51) ; Exemplary F1 0,38 contre 0,34, rappel 0,47 contre 0,66, précision 0,32 contre 0,23 ; 7 confusions entre extrêmes contre 17.
- **Attention** : **ne pas** utiliser la section 7 d'`Experiments` ni `oof_confusion.pdf` (forêt `max_depth=None`, conclusion fausse sur le rappel Commercial — c'est une des erreurs IA documentables).

### [E7] Test
- **À couvrir** : test utilisé une fois ; macro F1 + IC bootstrap ; les deux modèles sont plus hauts sur le test qu'en CV (petit test) → la CV reste l'estimation de référence ; objectif 0,55 presque atteint ; Commercial sur le test.
- **Où trouver** : `Experiments` [49]–[50] ; Figure `fig:test`.
- **Chiffres clés** : forêt 0,634 [0,550 ; 0,709] ; LR 0,515 [0,446 ; 0,583] ; Commercial : 25/37 trouvés par la forêt (précision 0,44) contre 29/37 (précision 0,33) ; accuracy forêt 0,76.
- **Attention** : l'audit montre que 28 lots du test sont des copies exactes de lots du train (effet faible : 0,634 → 0,626) — à mentionner ici ou en X2.

### [E8] Variables importantes
- **À couvrir** : principe de l'importance par permutation (sur les colonnes d'origine, sur les plis de validation) ; pays et altitude dominent ; défauts cat. 2 faibles mais stables ; `color` incertain ; années, humidité, région sans effet mesurable.
- **Où trouver** : `Experiments` section 11 [51]–[53] ; Figure `fig:importance`.
- **Chiffres clés** : pays 0,031 (± 0,029), altitude 0,021, `color` 0,014, défauts cat. 2 0,009 (positif dans les 5 plis).
- **Attention** : variables corrélées (pays/région/altitude) → l'importance se partage ; à dire comme limite.

---

## Analyse d'erreurs

### [A0] Introduction de la section
- **À couvrir** : prédictions out-of-fold du train ; test pas réutilisé ; `total_cup_points` utilisé seulement après la prédiction pour comprendre les erreurs ; hyperparamètres choisis sur le train → légèrement optimiste.
- **Où trouver** : `Final_Analysis` [0] et [7].

### [A1] Erreurs près des seuils
- **À couvrir** : les classes découpent un score continu et mesuré par des humains ; taux d'erreur selon la distance au seuil le plus proche ; la LR se trompe partout.
- **Où trouver** : `Final_Analysis` section 1 [11]–[14] ; Figure `fig:boundary`.
- **Chiffres clés** (forêt / LR) : < 0,5 point : 0,49 / 0,54 ; 0,5–1 : 0,36 / 0,51 ; 1–2 : 0,30 / 0,48 ; 2–3 : 0,24 / 0,42 ; ≥ 3 : 0,26 / 0,18 (seulement 50 lots, incertain).
- **Attention** : ne pas chiffrer l'erreur de mesure des dégustateurs sans source.

### [A2] Erreurs par pays
- **À couvrir** : peu d'erreurs dans les pays presque 100 % Specialty ; beaucoup dans les pays aux classes mélangées ; conclusion : le modèle apprend la qualité moyenne d'un pays plus que celle d'un lot.
- **Où trouver** : `Final_Analysis` section 2 [15]–[17] ; Tableau `tab:countries`.
- **Chiffres clés** : Colombie 0,11 … Brésil 0,20 ; Mexique 0,51 (30 % Commercial), Éthiopie 0,51 (54 % Exemplary), Hawaï 0,52.

### [A3] `color` manquant
- **À couvrir** : le modèle se trompe moins sur Exemplary/Commercial quand `color` manque, plus sur Specialty ; `color` manque pour tous les lots de 2010 et 79 % de 2011 ; 2010 a beaucoup d'Exemplary ; c'est un artefact de collecte qui disparaîtra pour de nouveaux lots.
- **Où trouver** : `Final_Analysis` section 3 [18]–[22] (deux tableaux).
- **Chiffres clés** : erreurs Exemplary 0,32 (manquant) contre 0,67 (connu) ; Commercial 0,28 contre 0,40 ; Specialty 0,47 contre 0,25 ; 2010 : 33 % Exemplary (45 lots) contre 4–13 % les autres années.

### [A4] Calibration
- **À couvrir** : définition d'une probabilité calibrée ; les poids de classe gonflent les probabilités des classes rares ; Brier ; conséquence : utiliser les scores pour classer, pas comme des chances ; recalibrer = nouveau modèle à évaluer.
- **Où trouver** : `Final_Analysis` section 4 [23]–[26] ; Figure `fig:calibration`.
- **Chiffres clés** : proba moyenne de la forêt 0,30 pour Commercial (part réelle 0,14), 0,22 pour Exemplary (0,08), 0,48 pour Specialty (0,78) ; Brier forêt 0,131 / 0,249 / 0,088 contre LR 0,164 / 0,307 / 0,125 ; quand la forêt dit ≈ 0,6 Commercial, c'est Commercial moins d'une fois sur deux.

### [A5] Seuil Commercial
- **À couvrir** : on peut signaler Commercial dès que le score dépasse un seuil ; courbe précision–rappel ; la forêt est au-dessus pour tout rappel > 0,2 ; au point par défaut, même rappel que la LR avec une meilleure précision ; pas de nouveau seuil appliqué au test (ce serait une nouvelle sélection) ; seuil à choisir selon les coûts.
- **Où trouver** : `Final_Analysis` section 5 [27]–[29] (tableau des points de fonctionnement) ; Figure `fig:pr`.
- **Chiffres clés** : AP 0,37 contre 0,35 (hasard 0,14) ; par défaut rappel 0,64 / précision 0,36 (forêt) contre 0,64 / 0,28 (LR) ; rappel 0,75 : seuil ≈ 0,31, précision 0,26 contre 0,24.
- **Attention** : en dessous de 0,2 de rappel, la LR est plus précise — ne pas écrire « meilleure partout ».

---

## Vue entreprise

### [M1] Problème métier
- **À couvrir** : torréfacteurs / coffee shops / importateurs reçoivent beaucoup d'échantillons ; chaque échantillon doit être torréfié et goûté ; on ne peut pas tout goûter et on a tendance à rester sur les origines connues ; un modèle imparfait sert s'il décide de l'**ordre** de dégustation ; classer n'a pas besoin de probabilités calibrées.
- **Où trouver** : `Final_Analysis` [30] (introduction de la section 6).
- **Attention** : pas de chiffres de coût (prix d'une séance, nombre d'échantillons) sans source.

### [M2] Effort de dégustation économisé
- **À couvrir** : principe de la courbe de gain ; résultat pour Exemplary et pour Commercial ; forêt et LR proches pour trouver les grands lots, forêt meilleure pour écarter les mauvais ; illustration dans l'app sur les lots de test.
- **Où trouver** : `Final_Analysis` section 6 [31]–[32] (tableau top 10/20/30 %) ; Figure `fig:gain` ; app, onglet « Rank a list of lots », case « Show the real class ».
- **Chiffres clés** : top 20 % → 60 % des Exemplary (forêt) / 62 % (LR), hasard 20 % ; écarter le top 20 % du score Commercial → 56 % des Commercial (forêt) contre 45 % (LR) ; dans l'app : les 54 premiers lots de test contiennent 17 des 21 Exemplary.
- **Attention** : le 17/21 est sur le test, plus facile que la CV → garder 60 % comme valeur réaliste.

### [M3] Cafés exotiques
- **À couvrir** : idée (un outil qui rassure peut pousser à goûter des origines peu connues) ; résultat sur les origines rares avec IC et hypothèses ; deux limites (une seule colonne « infrequent » pour toutes les origines rares, même pour un pays jamais vu ; les lots d'origine rare sont meilleurs que la moyenne dans le CQI, peut-être par sélection — non vérifié) ; conclusion : encourager à goûter, pas garantir.
- **Où trouver** : `Final_Analysis` section 7 [33]–[35].
- **Chiffres clés** : 13 pays, 47 lots (dont Burundi, Laos, Myanmar, Papouasie-Nouvelle-Guinée, Zambie) ; erreur 0,30, IC 95 % [0,17 ; 0,43] contre 0,32 ; 17 % d'Exemplary contre 8 % ; hypothèses de l'IC : lots indépendants, np ≈ 14 et n(1−p) ≈ 33 ≥ 10.
- **Attention** : c'est la partie la plus « personnelle » du rapport (ton idée de départ) — garde la nuance, elle sera appréciée.

### [M4] Application
- **À couvrir** : Streamlit ; même modèle final ; deux modes (un lot / une liste) ; ce qui est affiché (classe, trois scores, rang « plus haut que X % de nos lots », conseil « taste first » / « risk » / « normal priority » à partir du top 20 %) ; nettoyage des entrées ; avertissements (origine rare ou nouvelle, couleur manquante, altitude manquante, année > 2018).
- **Où trouver** : `app/app.py` (fonctions `score`, `warnings_for`) ; lancer `streamlit run app/app.py`.
- **Attention** : une capture d'écran rendrait la section concrète : l'enregistrer dans `report/figures/app.png` et l'insérer avec `\includegraphics`.

### [M5] Aller plus loin en entreprise
- **À couvrir** : données propres à l'entreprise (ses échantillons + ses notes) → réentraînement et suppression du biais CQI ; réentraînement à chaque récolte et suivi (part des « taste first » vraiment excellents) ; seuil fixé selon les coûts.
- **Où trouver** : audit `docs/AUDIT_ET_PISTES.md`, sections 8 et 11.

---

## Aller plus loin (à faire après le reste du rapport)

### [G1] Données ajoutées
- **À couvrir** : quel jeu de données, pourquoi lui (ce qu'il apporte que le pays seul n'apporte pas), clés de jointure, table de correspondance des noms de pays, année utilisée (récolte ou `grading_year − 1`, jamais une valeur postérieure au gradage).
- **Où trouver** : `docs/AUDIT_ET_PISTES.md`, section 12 (liens vérifiés, couvertures, pièges) ; le notebook de l'extension (à créer).
- **Options recommandées** : (1) jldbc pour retirer ou marquer les robustas et ajouter l'unité d'altitude, le laboratoire de gradage, la taille du lot ; (2) CQI 2022–2023 comme test temporel externe (ne jamais s'entraîner dessus) ; (3) climat pays-année CRU CY + FAOSTAT pour Taiwan.
- **Attention** : Berkeley Earth s'arrête en 2013 ; les données USDA sont révisées après coup ; le jeu 2022–2023 n'a que 3 lots `Commercial`.

### [G2] Protocole et résultats
- **À couvrir** : CV groupée par producteur (et test temporel si possible) ; même modèle avec et sans les nouvelles variables ; écart-type et, si possible, test corrigé ; conclusion honnête (un gain nul est un résultat).
- **Où trouver** : code de `Final_Analysis.ipynb` section 8 (`StratifiedGroupKFold`, groupes producteur → ferme → lot) à réutiliser.
- **Attention** : avec ≈ 36 pays × 9 ans, le pays absorbe déjà l'effet moyen : seul ce qui varie dans le temps ou à l'intérieur d'un pays peut aider.

---

## Discussion et conclusion

### [X1] Mode d'échec principal
- **À couvrir** : dépendance au pays et à l'altitude ; deux lots même pays/même altitude mais travail différent à la ferme → même prédiction ; lien avec A2.
- **Où trouver** : `Experiments` [54] (« Failure mode ») ; `Final_Analysis` [17].

### [X2] Nouvelles données et résultats de l'audit
- **À couvrir** : dérive temporelle ; raccourci `color` ; pays jamais vu → « infrequent » ; biais de sélection CQI ; altitudes en pieds sous 2800 non détectées ; doublons et producteurs partagés entre train et test ; robustas.
- **Où trouver** : audit `docs/AUDIT_ET_PISTES.md`, tableau section 3 (L5, L6, L7, L11, L14) et section 4 (P1, P3).
- **Chiffres clés (audit, pas encore dans un notebook)** : entraînement ≤ 2015 / test 2016–2018 → forêt **0,40**, LR 0,33 (contre 0,54 en CV aléatoire) ; 28/268 lots de test = copies de lots du train (test 0,634 → 0,626 sans eux) ; ≈ 40 % des lots de test ont un producteur vu en train ; CV groupée par producteur : forêt 0,541 → 0,529, LR 0,457 → 0,422 ; 28 robustas.
- **Attention** : c'est le passage le plus important pour la note « analyse critique ». Il faut d'abord ajouter ces contrôles à un notebook pour respecter « every number comes from this code ».

### [X3] Limites statistiques
- **À couvrir** : test petit (21 Exemplary) → IC large ; « ± » = écart-type des plis, pas un IC ; hyperparamètres de la forêt choisis sur le train pour le test de significativité et l'analyse out-of-fold ; choix parmi 17 modèles sur les mêmes plis (biais du gagnant).
- **Où trouver** : `Experiments` [43] et [50] ; audit section 6 (S1–S5).

### [X4] Suite du projet
- **À couvrir** : dataset contextuel (climat par pays-année, données CQI 2022–2023 comme test temporel, jldbc pour nettoyer) ; approche ordinale (prédire les points puis découper) ; calibration et seuils métier.
- **Où trouver** : audit sections 10 et 12.
- **Chiffres clés (indicatifs)** : régression sur les points + découpage aux quantiles des classes ≈ 0,551 ; aucune autre variante d'algorithme ne dépasse le bruit.

### [X5] Usage de l'IA
- **À couvrir** : outil utilisé et comment il a été contraint (règles du projet) ; renvoi à `ai_governance/` ; un exemple d'erreur trouvée et corrigée.
- **Où trouver** : `ai_governance/AI_AUDIT.md`, `PROMPT_LOG.md` ; erreurs de la session : analyse de la mauvaise forêt (semaine 3), §2.1 effacé par `0628ba6`.
- **Attention** : doit être cohérent avec ce que tu déclares dans `PROMPT_LOG.md` (−4 pts si usage non déclaré).

### [C1] Conclusion
- **À couvrir** : rappel du résultat principal (CV, test, significativité, objectif) ; ce que le modèle apprend (pays, altitude) et ne sait pas faire ; la valeur pour un torréfacteur (ordre de dégustation, ×3) ; les cafés exotiques (encourager, pas garantir) ; prochaine étape.
- **Où trouver** : conclusions `Experiments` [54] et `Final_Analysis` [36].
- **Attention** : aucun chiffre nouveau dans la conclusion.

---

## Annexe

### [S0] Cahier des charges (semaine 1)
- **À couvrir** : les 10 rubriques imposées par `docs/FullProject.pdf` (étape 5), une ou deux phrases chacune ; le plan de travail est déjà dans le tableau.
- **Où trouver** : `docs/FullProject.pdf` p. 3–4 ; ta version de la semaine 1 (commit `ae694f6` : `git show ae694f6:report/neurips_2026.tex`).
- **Chiffres clés** : objectifs = battre 0,46 en CV et atteindre 0,55 ; dataset 1337 lots, 11 variables, 3 classes.
- **Attention** : c'est un document « initial » : il peut parler du dataset contextuel comme d'un projet, sans prétendre qu'il est fait.
