# Audit technique et pistes d'amélioration — Coffee quality prediction

*Document de travail interne (6 décembre 2026), rédigé avec Claude Code. Ce n'est pas un livrable : ne pas le mettre dans le zip Moodle (les livrables doivent être en anglais).*

Toutes les valeurs marquées **[vérifié]** ont été recalculées pendant l'audit avec le code du dépôt (scripts dans le scratchpad de la session, reproductibles avec le venv du projet). Les valeurs marquées **[indicatif]** viennent d'une CV simple à 5 plis (non imbriquée) : elles servent à prioriser, pas à conclure.

Gravité : **Critique** = fausse une conclusion du rapport ou bloque un usage réel ; **Important** = à corriger ou à discuter dans le rapport ; **Mineur** = bonne pratique.

---

## 0. Résumé exécutif

1. **Pas de fuite de données classique** (aucun scaler/imputer/SMOTE/sélecteur ajusté hors pipeline, test utilisé une seule fois pour le choix du modèle, `total_cup_points` et notes sensorielles exclues). Le protocole de base est sain.
2. **Critique — la performance ne tient pas dans le temps.** Entraîné sur les lots gradés jusqu'en 2015 et testé sur 2016–2018, le random forest tombe à **0,40 de macro F1** (régression logistique : 0,33) **[vérifié]**, contre 0,54 en CV aléatoire. Le split aléatoire mélange les années : il surestime ce qu'on obtiendrait sur des lots futurs, ce qui est précisément l'usage en entreprise.
3. **Important — doublons et lots du même producteur entre train et test.** 28 des 268 lots de test ont exactement les mêmes 11 variables qu'un lot du train (même classe dans 87 % des cas) ; environ 40 % des lots de test ont un producteur présent dans le train **[vérifié]**. Impact mesuré faible pour la forêt (test 0,634 → 0,626 sans doublons ; CV groupée par producteur 0,541 → 0,529), plus fort pour la régression logistique (CV 0,457 → 0,422) **[vérifié]**. La conclusion « la forêt bat le baseline » tient, mais les chiffres absolus sont un peu optimistes.
4. **Le plafond vient des données, pas de l'algorithme.** Aucune variante testée (ExtraTrees, gradient boosting à catégories natives, target encoding, `max_features`, `balanced_subsample`) ne dépasse le random forest au-delà du bruit (±0,05) **[indicatif]**. Les leviers sont : plus de lots (données CQI plus récentes), meilleures variables (contexte pays/région, nettoyage de `region`), et une formulation ordinale (régression sur les points puis découpage : 0,551 **[indicatif]**).
5. **Important — 28 lots sont des robustas, pas des arabicas.** Notre jeu est exactement le fichier fusionné du dépôt GitHub jldbc (arabica + robusta) ; 28 lots correspondent au fichier robusta (Inde 13, Ouganda 10, États-Unis 2, Équateur 2, Vietnam 1 ; 22 en train, 6 en test) **[vérifié]** (empreinte pays + 4 notes sensorielles). Le robusta est noté avec un autre formulaire (Fine Robusta) : sa classe n'est pas comparable. À retirer, ou à marquer avec une variable `species`.
6. **Pour un niveau « quasi industriel »** : code de préparation dupliqué dans 3 notebooks + l'app (à factoriser en module), pas de tests, pas de validation de schéma, version Python non fixée, dataset Kaggle non versionné dans le notebook, pas de suivi de dérive.

---

## 1. Ce qui a été fait pendant cette session

1. **Mise à jour du dépôt** : le `git pull` était bloqué par 3 CSV non suivis (identiques à ceux du dépôt) ; suppression puis fast-forward de `main` (16 commits).
2. **État des lieux** : lecture du sujet (`FullProject.pdf`), de la politique de gouvernance, du rapport, des notebooks et des fichiers `ai_governance/`.
3. **Notebook `Final_Analysis.ipynb` (semaine 4)**, uniquement sur prédictions out-of-fold du train :
   erreurs près des seuils 80/85, erreurs par pays, valeurs manquantes de `color` (artefact de l'année de gradation), calibration (Brier, courbes de fiabilité), courbe précision–rappel `Commercial`, courbes de gain (vue entreprise), origines rares.
4. **Deux erreurs de la semaine 3 trouvées et corrigées** :
   - l'analyse « where does the gain come from » portait sur une forêt `max_depth=None` alors que le modèle final a `max_depth=10` ; le modèle final a le même rappel `Commercial` que le baseline (0,64) avec une meilleure précision (0,36 contre 0,28) — la conclusion « l'acheteur préférerait le baseline » était fausse ;
   - le commit `0628ba6` avait écrasé le §2.1 du rapport (objectif 0,55 et métrique secondaire perdus alors que le §4 y renvoyait).
5. **Rapport réécrit** en rapport final : résumé, introduction, dataset corrigé, §3 restauré, §4 sur le modèle final, analyse d'erreurs, section « From a Model to a Business Tool », discussion, conclusion orientée entreprise, déclaration d'usage de l'IA, cahier des charges en annexe.
6. **SciencePlots** (style `science`, `no-latex`) pour les 9 figures, à la taille d'impression ; les deux notebooks ont été réexécutés (scores identiques, seuls les temps changent).
7. **Application Streamlit** `app/app.py` : score d'un lot ou classement d'une liste, conseils (« taste first », « risk »), avertissements (origine rare, couleur manquante, altitude, année > 2018) ; testée avec `AppTest`.
8. `requirements.txt` (SciencePlots 2.2.2, streamlit 1.68.0) et `README.md` mis à jour ; notes de correction ajoutées dans `Experiments.ipynb`.
9. **Cet audit** (fuite, preprocessing, modélisation, statistiques, reproductibilité) avec contrôles chiffrés.

Rien n'a été commité.

---

## 2. Ce qu'il reste à faire pour le rendu

- [ ] Compiler le rapport (Overleaf), relire en entier, vérifier la longueur (≈ 12 pages) et les figures.
- [ ] Décider quels résultats de cet audit entrent dans le rapport (au minimum : validation temporelle et doublons, en « Limits »).
- [ ] Renommer en `report/Report_Group_XX.pdf` (attention : `.gitignore` exclut `report/*.pdf`, l'ajouter directement au zip).
- [ ] `ai_governance/` : entrées `PROMPT_LOG` et `AI_AUDIT` à ton nom (matière : les 2 erreurs de la semaine 3, et mes propres erreurs rattrapées : altitude « > 5000 m » inventée, domination de la courbe PR sur-affirmée, `tight_layout` retiré par erreur) ; corriger le statut de la faille 1 (le scorer est déjà dans le notebook) ; `CONTRIBUTIONS.md` (`LainD` = Arthur).
- [ ] Mettre à jour `CLAUDE.md` (semaine 3 faite, `ai_governance/` existe, nouveaux fichiers).
- [ ] Slides de soutenance + préparer les questions « what-if » (dérive temporelle, valeurs aberrantes, hypothèses violées).
- [ ] Archive `Group_XX_DS_Project.zip`, commit sur une branche + PR.
- [ ] Retirer ou marquer les 28 robustas (L14) — idéalement avant le rendu, sinon le signaler dans « Limits ».
- [ ] Ensuite : second dataset (section 12).

---

## 3. Fuite de données (data leakage)

| # | Point contrôlé | Verdict | Preuve | Gravité | Action |
|---|---|---|---|---|---|
| L1 | Imputer, scaler, encodeur, SMOTE, sélecteurs dans le pipeline | OK | `make_model()` clone le préprocesseur ; SMOTE dans `imblearn.Pipeline` | — | — |
| L2 | `total_cup_points` et notes sensorielles exclues | OK | `USE_SENSORY_FEATURES = False`, `assert` sur les colonnes | — | — |
| L3 | Test utilisé une seule fois pour le choix | OK | section 10 d'`Experiments` ; `Final_Analysis` n'utilise que l'OOF | — | — |
| L4 | Cohérence classe / points | OK | 0 lot mal étiqueté par rapport aux seuils 80/85 **[vérifié]** | — | — |
| L5 | **Doublons exacts train/test** | Fuite partielle (dépendance de groupe) | 28/268 lots de test ont les mêmes 11 variables qu'un lot du train (87 % même classe) ; 132 lots concernés dans tout le jeu. Ce ne sont **pas** des copies du même lot : aucune paire n'a la même note (écart moyen 1,45 point), et 23 des 38 paires ont le même producteur (6 inconnus) → lots différents du même producteur, même année, même fiche de production **[vérifié]** | Important | Dédoublonner ou grouper les doublons dans le split ; citer l'effet (0,634 → 0,626) |
| L6 | **Même producteur/ferme dans train et test** | Fuite de groupe | ≈ 40 % des lots de test ont un producteur vu en train ; CV groupée : RF 0,541 → 0,529, LR 0,457 → 0,422 **[vérifié]** | Important | `StratifiedGroupKFold` (groupe = producteur, sinon ferme, sinon lot) pour la CV et le split final |
| L7 | **Split aléatoire alors que l'usage est futur** | Optimisme temporel | Train ≤ 2015 / test 2016–2018 : RF 0,40, LR 0,33 ; mix de classes différent (87 % Specialty, 5 % Exemplary) **[vérifié]** | Critique | Ajouter une validation temporelle comme protocole principal ou complémentaire ; discuter le décalage de prior |
| L8 | Seuils de nettoyage (2800 m, 5–15 %) choisis en regardant tout le jeu (test inclus) | Fuite « humaine » très faible | `describe()` et listes d'aberrants sur `df` complet (cellules 5, 21–27) | Mineur | Dire que les seuils viennent du domaine ; idéalement les fixer sur le train |
| L9 | EDA initiale sur tout le jeu | Très faible | cellules 5, 12 sur `df` complet ; l'analyse des variables est bien sur le train | Mineur | — |
| L10 | Hyperparamètres de la forêt choisis sur tout le train puis utilisés en OOF (`Final_Analysis`, permutation importance, test de Nadeau–Bengio) | Léger optimisme | documenté dans les notebooks et le rapport | Mineur | Déjà signalé ; la CV imbriquée reste l'estimation de référence |
| L11 | `color` manquant ≈ « gradé en 2010–2011 » | Raccourci (shortcut), pas une fuite | 100 % de `color` manquant en 2010, 79 % en 2011 **[vérifié]** | Important | Tester un modèle sans indicateurs de manquants / sans `color` |
| L12 | `grading_year` comme variable | Raccourci temporel | hors domaine en production (> 2018) ; en validation temporelle, l'enlever aide la LR (0,33 → 0,37) mais pas la RF (0,40 → 0,35) **[vérifié]** | Important | Remplacer par des variables stables (durée de stockage, voir §10) |
| L14 | **Robustas mélangés aux arabicas** | Cible incohérente pour 2 % des lots | 28 lots retrouvés dans le fichier robusta de jldbc **[vérifié]** | Important | Les retirer (et le dire dans le rapport) ou ajouter `species` |
| L13 | Défauts et humidité mesurés au gradage | OK pour l'usage | un acheteur peut mesurer défauts verts et humidité sans torréfier | — | Le préciser dans le rapport |

---

## 4. Nettoyage et préprocessing

| # | Constat | Gravité | Recommandation |
|---|---|---|---|
| P1 | **Pays faux** : 10 lots « United States » avec des régions d'autres pays (6 × Antioquia = Colombie, Chikmagalur = Inde, Berastagi = Indonésie, « Kwanza Norte Province, Angola ») **[vérifié]** | Important | Corriger le pays à partir de la région (table de correspondance), ou marquer comme inconnu |
| P2 | `region` = texte libre, 356 valeurs, fautes (« Chikmagalur Karnataka Indua »), pays répété dans la région ; seules 20 des 313 régions du train ont au moins 10 lots, et 53 % des lots du train tombent dans le groupe « infrequent » **[vérifié]** | Important | Normaliser (minuscules, accents, suppression du pays), mapper vers une région administrative (niveau 1) ; c'est aussi la clé de jointure pour du contexte fin |
| P3 | Altitudes en pieds sous le seuil de 2800 non détectées (ex. 2600 ft ≈ 800 m lu comme 2600 m) | Important | Comparer à l'altitude typique de la région/du pays ; utiliser les colonnes altitude basse/haute et l'unité du jeu CQI original si disponibles |
| P4 | Seuil 2800 m : des fermes existent au-delà de 2500 m (Éthiopie, Colombie), mais 2800 reste plausible | Mineur | Garder, mais le justifier par une source |
| P5 | `harvest_year` : 63 valeurs non lisibles → NaN ; formats « 4T/2010 » (trimestre) mal compris ; 2 lots avec récolte postérieure au gradage **[vérifié]** | Mineur | Parser les trimestres, signaler les incohérences |
| P6 | Imputation par la médiane globale (pas par pays) | Mineur | Tester `IterativeImputer`, ou une médiane par pays calculée dans le pipeline |
| P7 | `StandardScaler` appliqué aux indicateurs de manquants (valeurs jusqu'à 4,3) : poids excessif pour k-NN/SVM | Mineur | Ne pas mettre à l'échelle les indicateurs (`ColumnTransformer` séparé) |
| P8 | One-hot `min_frequency=10` : seuil arbitraire, non optimisé | Mineur | L'inclure dans la grille (5, 10, 20) |
| P9 | SMOTE après one-hot = lots synthétiques irréalistes (documenté) | Mineur | `SMOTENC` si on veut vraiment tester le suréchantillonnage |
| P10 | `farm_name` / `producer` supprimés : logique pour la généralisation, mais ils servent de **groupes** (L6) | — | Les garder hors variables, mais les utiliser pour le split |
| P11 | Le notebook retélécharge le dataset avec `force_download=True` sans fixer la version Kaggle | Important (reproductibilité) | Fixer la version (`.../versions/1`) ou ne plus retélécharger (les CSV sont dans git) |

---

## 5. Modélisation et évaluation

| # | Constat | Gravité | Recommandation |
|---|---|---|---|
| M1 | Grilles petites : la forêt ne règle ni `max_features`, ni `n_estimators`, ni `class_weight` ; HGB sans arrêt anticipé | Mineur | Recherche aléatoire/bayésienne dans la CV imbriquée ; mais les essais montrent peu de marge **[indicatif]** |
| M2 | Sélection parmi 17 modèles sur les mêmes plis externes : le « meilleur » est légèrement optimiste (biais du gagnant) | Mineur | Le dire ; une validation temporelle ou un jeu externe règle la question |
| M3 | Règle de décision = argmax de probabilités non calibrées et pondérées | Important | Seuils par classe choisis en CV selon un coût métier ; recalibration (`CalibratedClassifierCV`) |
| M4 | **Décalage de prior** en production (2016–2018 : 87 % Specialty contre 78 %) | Important | Correction de prior des probabilités (règle de Bayes) et recalibration périodique |
| M5 | Structure ordinale des classes ignorée | Important | Régression sur `total_cup_points` puis découpage aux quantiles de classes : 0,551 ± 0,045 **[indicatif]** (découpage fixe à 80/85 : 0,470, car la régression écrase les extrêmes) |
| M6 | Importance par permutation sur variables corrélées (pays/région/altitude) : importance partagée, sous-estimée | Mineur | Permutation groupée, ou SHAP (non installé) |
| M7 | Le stacking utilise une méta-LR « balanced » qui ramène au comportement du baseline | Mineur | Méta-modèle non pondéré + seuils |
| M8 | Pas d'incertitude par lot | Important (usage métier) | Prédiction conforme (ensembles de classes « Specialty ou Exemplary » à 90 %) : très parlant pour un acheteur |
| M9 | k-NN sur one-hot + indicateurs mis à l'échelle : distance dominée par les indicateurs | Mineur | Voir P7 |

---

## 6. Rigueur statistique

| # | Constat | Gravité | Recommandation |
|---|---|---|---|
| S1 | « 0,54 ± 0,05 » = écart-type des plis, pas un intervalle de confiance | Mineur | Le dire ; un IC de la moyenne demande une CV répétée (avec la correction de Nadeau–Bengio) |
| S2 | IC bootstrap du test non apparié entre modèles | Mineur | Bootstrap apparié de la **différence** RF − LR sur le test |
| S3 | Test de Nadeau–Bengio fait avec la forêt `max_depth=None` (pas le modèle final) | Mineur | Documenté ; refaire avec `max_depth=10` pour la cohérence |
| S4 | IC binomial des origines rares : approximation normale (np ≈ 14) | Mineur | Intervalle de Wilson, plus fiable pour les petits effectifs |
| S5 | Pas de correction pour comparaisons multiples (17 modèles) | Mineur | Un seul test formel (RF vs baseline) : acceptable, à préciser |

---

## 7. Reproductibilité et code (niveau « industriel »)

| # | Constat | Gravité | Recommandation |
|---|---|---|---|
| R1 | Préprocessing copié dans 3 notebooks + l'app : risque de divergence | Important | Module `src/coffee/` (`data.py` chargement/nettoyage, `features.py`, `model.py`), importé partout |
| R2 | Version de Python non fixée : `Classification.ipynb` a tourné en Python 3.14, le venv local est en 3.12 | Important | `.python-version` + mention dans le README |
| R3 | Aucun test | Important | `pytest` : règles de nettoyage, schéma, absence de fuite (le pipeline ne voit pas le test), déterminisme, colonnes de sortie de l'app |
| R4 | Pas de validation de schéma des entrées | Important | Contrôles de types/plages (pandera ou asserts) au chargement et dans l'app |
| R5 | Modèle non sérialisé, réentraîné au démarrage de l'app ; pas de versionnage | Mineur (démo) / Important (prod) | `joblib` + métadonnées (version des données, du code, des hyperparamètres, métriques) ; « model card » |
| R6 | Pas de suivi d'expériences | Mineur | MLflow (ou un CSV de résultats versionné) |
| R7 | Notebooks : sorties contenant des chemins absolus de la machine d'Azel | Mineur | Réexécuter `Classification.ipynb` avant le rendu |
| R8 | Pas de CI | Mineur | GitHub Actions : tests + exécution rapide des notebooks |

---

## 8. Application

| # | Constat | Gravité | Recommandation |
|---|---|---|---|
| A1 | CSV importé : `harvest_year` en texte libre non parsé (le pipeline attend un nombre) | Important | Réutiliser la fonction de nettoyage du module commun (R1) |
| A2 | Pas de contrôle des plages (altitude en pieds, humidité en fraction 0,11…) | Important | Validation + messages clairs |
| A3 | Modèle entraîné sur le train seulement (choix volontaire pour la démo) | — | En production : réentraîner sur tous les lots étiquetés, puis à chaque récolte |
| A4 | Rang calculé par rapport aux lots CQI 2010–2018 | Important | En production : rang par rapport aux offres récentes de l'entreprise |
| A5 | Pas de journalisation des prédictions ni de retour des dégustations | Important (prod) | Enregistrer prédiction + note de dégustation réelle → réentraînement et suivi de performance |

---

## 9. Rapport et gouvernance

- Ajouter dans « Limits » : validation temporelle (0,40), doublons/groupes (effet mesuré), pays faux.
- `AI_AUDIT.md` : au moins 1 entrée à ton nom (sinon −2 pts individuels). Candidates : écrasement du §2.1 (`0628ba6`) ; analyse de la mauvaise forêt (semaine 3) ; doublons train/test non détectés par l'IA en semaine 2.
- `PROMPT_LOG.md` : les blocs fournis pendant la session (semaine 4, SciencePlots/app, audit).
- Le rapport dit « every number comes from this code » : vrai pour les notebooks et l'app ; si tu intègres des chiffres de cet audit, ajoute d'abord les contrôles correspondants dans un notebook.

---

## 10. Pistes d'amélioration des modèles (par priorité)

**Résultats des essais rapides** (CV stratifiée 5 plis sur le train, mêmes plis que le projet, macro F1) **[indicatif]** :

| Variante | Macro F1 |
|---|---|
| Random forest `max_depth=10` (référence) | 0,541 ± 0,056 |
| Régression RF sur les points + découpage aux quantiles des classes | 0,551 ± 0,045 |
| ExtraTrees `max_depth=10` | 0,549 ± 0,043 |
| TargetEncoder + RF | 0,531 ± 0,039 |
| RF `class_weight="balanced_subsample"` | 0,530 ± 0,052 |
| HistGradientBoosting, catégories natives | 0,529 ± 0,046 |
| RF `max_features=0.3` / `0.5` | 0,524 / 0,521 |
| Régression RF + découpage fixe 80/85 | 0,470 ± 0,072 |
| TargetEncoder + régression logistique | 0,438 ± 0,043 |

Aucune différence n'est significative : changer d'algorithme ne suffira pas.

1. **Changer le protocole d'abord** : validation temporelle + CV groupée par producteur, dédoublonnage. Toutes les comparaisons suivantes doivent se faire avec ce protocole, sinon on optimise un score irréaliste.
2. **Plus de données du même type** : lots CQI plus récents (voir §12) → jeu de test temporel externe et plus d'exemples `Exemplary`.
3. **Variables** :
   - durée de stockage = `grading_year − harvest_year` (un café vert vieillit) ; la part d'`Exemplary` varie avec (5 % à 0 an, 16 % à 1 an) mais c'est confondu avec 2010 **[vérifié]** → à tester proprement ;
   - altitude relative au pays (altitude − médiane du pays, calculée dans le pipeline) : « haut pour son pays » ;
   - nettoyage de `region` (P2) puis encodage ;
   - regroupement des variétés (familles Bourbon/Typica, Gesha, hybrides type Catimor) et des méthodes de traitement ;
   - suppression des raccourcis (`color` manquant, années) pour un modèle robuste.
4. **Formulation ordinale** : régression sur les points (cible autorisée, jamais en variable) + seuils appris dans les plis ; ou décomposition ordinale (Frank & Hall). À réévaluer en CV imbriquée.
5. **Décision métier** : seuils par classe selon les coûts, correction de prior, calibration ; prédiction conforme pour donner des ensembles de classes avec garantie de couverture.
6. **Modèles** : ExtraTrees et gradient boosting (LightGBM/CatBoost, non installés) une fois le protocole et les variables fixés ; recherche d'hyperparamètres bayésienne (Optuna) dans la CV imbriquée.

---

## 11. Feuille de route vers un niveau « quasi industriel »

1. **Données** : schéma validé, nettoyage dans un module testé, versionnage des données (hash du CSV, version Kaggle), table de correction des pays et des régions.
2. **Validation** : protocole temporel et groupé, jeu de test externe (lots récents), suivi de la stabilité des hyperparamètres.
3. **Modèle** : pipeline unique sérialisé avec métadonnées, calibration, seuils métier, model card (données, usage prévu, limites : origines rares, années hors domaine, raccourci `color`).
4. **Service** : app branchée sur le module commun, validation des entrées, journalisation, conteneur Docker.
5. **Suivi** : dérive des entrées (part des pays, altitude, part de manquants), performance sur les nouveaux lots dégustés, réentraînement à chaque récolte, alerte quand la part de lots « taste first » réellement excellents baisse.
6. **Boucle de retour** : les notes de dégustation de l'entreprise deviennent des étiquettes → modèle adapté à ses offres et à son goût, et suppression du biais de sélection CQI.

---

## 12. Second dataset à croiser

Recherche faite par un sous-agent : il a vérifié chaque URL par requête HTTP (ou par l'API publique de Kaggle) et a téléchargé les principaux jeux pour les comparer aux nôtres. J'ai revérifié moi-même le point le plus important (les 28 robustas). Exceptions non vérifiables automatiquement (erreur 403) : imf.org, mapspam.info, berkeleyearth.org.

### 12.1 Plus de lots du même type (même cible)

| Jeu | Lien | Contenu | Recouvrement avec nos 1337 lots | Usage |
|---|---|---|---|---|
| **jldbc (source d'origine, licence MIT)** | https://github.com/jldbc/coffee-quality-database (miroir Kaggle : https://www.kaggle.com/datasets/volpatto/coffee-quality-database-from-cqi) | Extraction de janvier 2018 : 1311 arabica + 28 robusta, 44 colonnes | **100 % les mêmes lots** (pas de nouvelles étiquettes) | Enrichissement et nettoyage au niveau du lot |
| **CQI 2022–2023 (fatihb)** | https://www.kaggle.com/datasets/fatihb/coffee-quality-data-cqi | 207 arabica gradés en 2022–2023, mêmes colonnes de production | Aucun lot commun (dates différentes), 26 fermes en commun | **Jeu de test temporel externe** |
| CQI 2023 (erwinhmtang) | https://www.kaggle.com/datasets/erwinhmtang/coffee-quality-institute-reviews-may2023 | 1509 lignes = 1311 anciennes + 198 nouvelles (194 déjà dans fatihb) | Union ≈ 211 lots nouveaux | À fusionner avec fatihb, puis dédoublonner |

Colonnes de jldbc absentes de notre jeu : `Species`, `In.Country.Partner` (le laboratoire de gradage), `Number.of.Bags` × `Bag.Weight` (taille du lot), `Certification.Body`, `altitude_low/high_meters`, `unit_of_measurement` (utile pour P3, altitudes en pieds), date de gradage complète, `Mill`, `Company`, `Owner`. **À exclure** : `Quakers` (comptés à la torréfaction/dégustation : mesure du moment du gradage, fuite limite) et `Expiration` (= date de gradage + 1 an). Jointure : l'empreinte des notes sensorielles relie les 1337 lots (10 collisions à départager avec une colonne de production) ; utiliser la cible comme identifiant de jointure est acceptable si on le documente et qu'aucune note n'entre dans les variables.

Particularités du jeu 2022–2023 : seulement 3 lots `Commercial`, 156 `Specialty`, 48 `Exemplary` ; Taiwan = 61 lots sur 207 ; altitude en texte brut (à reparser) ; noms de pays différents (« Tanzania, United Republic Of ») ; formulaire de dégustation légèrement changé. C'est donc un test de **robustesse à la dérive** (surtout la frontière Specialty/Exemplary), à analyser classe par classe. **Ne pas s'entraîner dessus**, sinon on perd le test temporel. Aucun jeu plus récent n'existe sur Kaggle.

À éviter : les nombreuses copies de jldbc sur Kaggle (adampq — sans coordonnées malgré son titre —, ankurchavda, endofnight17j03, TidyTuesday 2020) et de fatihb ; `razanihababdellatif/coffee-quality-and-pricing-benchmark` (données **synthétiques**) ; les avis CoffeeReview.com (cafés torréfiés, autre échelle, autre population) ; Cup of Excellence 2021–2023 (uniquement des scores ≥ 87, donc une seule classe).

### 12.2 Contexte pays × année (jointure sur `country_of_origin` + année)

Règles : utiliser l'année de récolte ou `grading_year − 1`, **jamais** des valeurs postérieures au gradage (information du futur) ; s'attendre à des gains modestes (≈ 36 pays × 9 ans, le one-hot du pays absorbe déjà l'effet moyen ; le gain viendra des variations dans le temps, par exemple la crise de la rouille au Mexique 2012–2015) ; valider en CV groupée par pays-année ou en split temporel.

| Source | Lien | Couverture | Pièges | Effort / valeur |
|---|---|---|---|---|
| **CRU CY v4.09** (moyennes nationales de CRU TS : température, précipitations, jours de pluie, gel…) — OGL v3 | https://crudata.uea.ac.uk/cru/data/hrg/cru_ts_4.09/crucy.2503061057.v4.09/countries/ | 1901–2024, mensuel/saisonnier/annuel | **Fichiers séparés pour Hawaï et Porto Rico** (« Puerto_Rica »), pas de Taiwan | Faible / moyenne — meilleure source climat pays-année |
| **FAOSTAT Temperature change (ET)** — CC BY 4.0 | https://www.fao.org/faostat/en/#data/ET | 1961–2025, anomalies vs 1951–1980 | Couvre Taiwan (« China, Taiwan Province of »), pas Hawaï | Faible / faible-moyenne — complète CRU |
| **USDA FAS PSD Coffee** — domaine public | https://apps.fas.usda.gov/psdonline/app/index.html#/app/downloads | 1960–2026, production arabica/robusta, exportations, stocks | Année de campagne ≠ année civile ; valeurs révisées après coup ; manque Myanmar, Maurice, Hawaï séparément | Faible / faible-moyenne |
| FAOSTAT QCL (production, surface, **rendement**) — CC BY 4.0 | https://www.fao.org/faostat/en/#data/QCL | 1961–2022 | noms FAO (« Viet Nam »…) | Faible / faible |
| ICO (Organisation internationale du café) | https://ico.org/resources/historical-data-on-the-global-coffee-trade/ (payant ; miroir Kaggle : https://www.kaggle.com/datasets/yamaerenay/ico-coffee-dataset-worldwide) | 1990–2018 | manque Taiwan, Hawaï, Chine, Myanmar (≈ 200 lots) | Faible / faible — USDA/FAO couvrent mieux |
| Prix du café (World Bank Pink Sheet) — CC BY 4.0 | https://www.worldbank.org/en/research/commodity-markets | mensuel depuis 1960 | une seule valeur mondiale par mois, colinéaire avec l'année | Faible / faible |
| World Bank WDI (PIB/habitant, part de l'agriculture) — CC BY 4.0 | API : https://api.worldbank.org/v2/ | annuel | **pas de Taiwan** | Faible / faible |
| ~~Berkeley Earth (Kaggle)~~ | — | les températures par pays **s'arrêtent en 2013** | — | À éviter |

Table de correspondance des pays nécessaire : Taiwan → « China, Taiwan Province of » (FAO) ; Tanzania → « United Republic of Tanzania » ; Vietnam → « Viet Nam » ; Laos → « Lao People's Democratic Republic » ; Cote d'Ivoire → « Côte d'Ivoire » (FAO/ICO) ou « Ivory_Coast » (CRU) ; United States (Hawaii) → « Hawaii » (CRU) ; United States (Puerto Rico) → « Puerto_Rica » (CRU) / « Puerto Rico » (FAO).

### 12.3 Contexte géographique fin (région / altitude)

Le géocodage automatique (Nominatim) des 100 couples pays–région les plus fréquents s'est souvent trompé : « Oriente » (Guatemala, 80 lots) placé au Mexique, « Cerrado » sur une banlieue, « South Of Minas » (68 lots) introuvable. Il faut une **table faite à la main** pour les 60 à 100 couples les plus fréquents (≈ 80–90 % des lots), en reliant chaque couple au centroïde d'une région administrative (GADM https://gadm.org ou GeoNames https://www.geonames.org), avec un repli au niveau pays et un drapeau « imprécis ». Ensuite :

- **altitude SRTM** au centroïde de la région (OpenTopoData, https://www.opentopodata.org) pour imputer les 269 altitudes manquantes : probablement la variable géographique la plus utile ;
- climat ponctuel : NASA POWER (https://power.larc.nasa.gov/docs/services/api/, sans compte), CHIRPS pour les précipitations (https://www.chc.ucsb.edu/data/chirps), ERA5-Land (compte Copernicus) ;
- statiques, donc sans risque temporel : normales WorldClim 2.1 (https://www.worldclim.org/data/worldclim21.html), sols SoilGrids (https://soilgrids.org).

Risques : erreurs de géocodage, centroïde ≠ ferme, fenêtres climatiques qui dépassent la date de gradage (utiliser les 12 mois avant la récolte), calendriers de récolte différents (Brésil mai–sept., Amérique centrale nov.–mars, deux récoltes au Kenya et en Colombie).

### 12.4 Recommandation (extension de 1 à 2 semaines)

1. **jldbc comme enrichissement et nettoyage (≈ 1 jour)** : retirer ou marquer les 28 robustas, corriger les pays faux, récupérer l'unité d'altitude et `altitude_low/high`, ajouter le laboratoire de gradage (`In.Country.Partner`), la taille du lot et l'organisme de certification. Meilleur rapport valeur/temps, et rend l'histoire des données plus honnête.
2. **CQI 2022–2023 comme test temporel externe (2–3 jours)** : vraie évaluation hors période, très valorisante dans le rapport ; à présenter comme un test de robustesse à la dérive, avec des métriques par classe.
3. **Climat pays-année CRU CY + FAOSTAT ET pour Taiwan (1–2 jours)** : anomalies de température et de précipitations avant la récolte, relatives à la normale du pays ; évaluer en CV groupée.
4. **USDA PSD (production, exportations), éventuellement rendement FAOSTAT (1 jour)** : capte les chocs d'offre (rouille 2012–2014) ; à tester avec le point 3.
5. **Bonus (3–5 jours)** : géocodage des régions + altitude SRTM + climat NASA POWER/CHIRPS + SoilGrids ; seule voie vers un signal infra-national, à faire après 1 à 3.

Le point 2 répond directement à la faiblesse principale trouvée par l'audit (L7, performance dans le temps) ; les points 1, 3 et 5 sont ceux qui peuvent aider le modèle sur les origines rares (argument « cafés exotiques » du rapport).
