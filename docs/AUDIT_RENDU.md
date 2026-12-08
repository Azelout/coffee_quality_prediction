# Audit avant rendu — Coffee quality prediction

*Document de travail interne (9 décembre 2026), rédigé avec Claude Code à la demande de Thomas. En français, à ne pas mettre dans le zip Moodle. Il complète `AUDIT_ET_PISTES.md` (6 décembre) : ici on vérifie la conformité aux documents du cours (`PROJECT BRIEF GOVERNANCE POLICY.pdf`, `FullProject.pdf`, `LAB6-EnsembleLearning.pdf`) et la reproductibilité réelle.*

## Méthode

- Lecture des 3 documents du cours et comparaison point par point avec le dépôt.
- **Ré-exécution complète** des 4 notebooks dans l'ordre du README, sur une copie propre du dépôt (aucun fichier du dépôt modifié), avec le venv créé à partir de `requirements.txt` (Python 3.13.7).
- Comparaison des sorties texte de chaque cellule avec les sorties commitées.
- Vérification des chiffres cités dans le rapport, test de l'app (`streamlit.testing.v1.AppTest` + entrées mal formées), compilation LaTeX du rapport, lancement de `scripts/audit_checks.py --quick`, lecture de l'historique git.

## 0. Résumé

| | Verdict |
|---|---|
| Fuite de données | **OK.** Aucune transformation ajustée hors pipeline, SMOTE dans `imblearn.Pipeline`, sélection de variables dans le pipeline, test utilisé une fois pour le choix du modèle |
| Reproductibilité des résultats | **OK après correction d'un bug bloquant** : les 4 notebooks redonnent exactement les mêmes sorties, mais `Classification.ipynb` **efface `dataset/external/`** (voir R1) |
| Données Kaggle | Identiques octet pour octet aux CSV du dépôt (version 1 du jeu, licence CC0) |
| Exigences LAB 6 et Cheng 2024 | **OK** : grid search du baseline, bagging, voting, stacking, tableau coût/interprétabilité, filtre/wrapper/embedded dans la CV |
| Statistiques | **OK** : t-test corrigé de Nadeau–Bengio, Shapiro–Wilk, repli Wilcoxon, IC bootstrap |
| App | Fonctionne ; plante sur un CSV dont `harvest_year` est du texte (A1) |
| **Rapport** | **Bloquant** : 33 encadrés `\afaire` sur ~45, résumé non final, plusieurs phrases fausses dans les parties rédigées, pas de PDF final |
| **Gouvernance** | **Bloquant** : 2 entrées `PROMPT_LOG` sur 4 minimum, 3 failles sur 4 minimum, matrice des modules vide, usage de l'IA non déclaré (semaines 3 et 4) |

Pénalités en jeu si rien n'est fait : −4 (IA non déclarée), −2 × 2 individuels (Arthur et Vladimir), note « Error Auditing » plafonnée (< 4 failles), note « Prompt Guardrails » (< 4 entrées).

---

## 1. Bloquant pour le rendu

### G — Gouvernance (`PROJECT BRIEF`, rubriques 1, 2, 3 et pénalités)

| # | Constat | Conséquence | Action |
|---|---|---|---|
| G1 | `PROMPT_LOG.md` : 2 entrées (Azel, Thomas) ; le minimum est **4** | Rubrique 1 (4 pts) « fewer than 4 entries » = insuffisant | Entrées d'Arthur (audit / semaine 4) et de Vladimir |
| G2 | `AI_AUDIT.md` : 3 failles (Azel, Arthur, Thomas) ; le minimum est **4** | Rubrique 2 (5 pts) | Faille de Vladimir. Candidates déjà trouvées : forêt `max_depth=None` analysée au lieu du modèle final (semaine 3) ; commit `0628ba6` qui efface le §2.1 du rapport ; score de test dépendant de la graine et de l'ordre des lignes (voir T3) ; `kagglehub` qui efface `dataset/` (voir R1) |
| G3 | Arthur n'a pas d'entrée `PROMPT_LOG`, Vladimir n'a ni entrée ni faille | **−2 pts individuels** chacun | Idem G1, G2 |
| G4 | **Usage de l'IA non déclaré.** Les commits `bad52e0`, `b898f4b`, `09b2b9d`, `48f6165` (LainD = Arthur) sont co-signés `Claude Opus 5.5` : `Final_Analysis.ipynb`, `app/app.py`, `scripts/audit_checks.py`, réécriture du rapport, `rapport_human.tex`, `FICHES_REDACTION.md`. Aucune entrée ne les couvre. Même chose pour `Experiments.ipynb` et la section 4 du rapport (Azel, d'après `TODO.md`) | **−4 pts pour le groupe** | Entrée `PROMPT_LOG` d'Arthur (semaine 4) + lignes dans « Other AI-assisted content » pour tout le reste |
| G5 | `CONTRIBUTIONS.md` : matrice des 4 modules entièrement en TODO ; champs « Module » en TODO dans les entrées ; `LainD` non attribué ; commit « minor work changes » non décrit ; tableau des travaux arrêté au 27 novembre (sauf ma ligne) | Rubrique 3 (« balanced workload ») ; soutenance (chacun défend **son** module) | Décider les 4 modules en équipe (ex. : données et préparation / modèles et expériences / analyse d'erreurs et robustesse / app et contexte marché) |
| G6 | `ai_governance/AI_PROMPT.md` : fichier vide, non demandé | Donne une impression d'inachevé | Le supprimer |
| G7 | Faille 1 : statut « notebook TODO », alors que le scorer est dans `Classification.ipynb` depuis `35546c4` | Incohérence visible | Passer à « Fixed » |

### W — Rapport (rubrique 4 + jalon semaine 4, 30 %)

| # | Constat | Action |
|---|---|---|
| W1 | `neurips_2026_human.tex` compile (9 pages, une seule `Overfull \hbox` de 43 pt vers les lignes 137–145) mais contient **33 encadrés `\afaire`** : I3–I4, D4, B3–B4, E1–E8, A0–A5, M1–M5, G1–G2, X1–X5, C1, S0 | Rédiger ; c'est le gros du travail restant |
| W2 | Pas de `report/Report_Group_XX.pdf` ; `.gitignore` exclut `report/*.pdf` | L'ajouter directement au zip |
| W3 | Le résumé est un premier jet sans résultat (« will help us make sure our predictions are accurate ») | À réécrire à la fin avec les chiffres |
| W4 | **Phrases fausses dans les parties déjà rédigées :** | |
| | « 4 over 5 classes are in the 80 to 90 range » : il y a 4 classes, pas 5 | Corriger |
| | « 10/10 usability score on kaggle, which ensure us to have exploitable results » : la note d'utilisabilité de Kaggle mesure la documentation, pas la qualité ; le jeu contient 28 robustas et 10 lots au mauvais pays | Retirer ; citer plutôt la licence (CC0) et l'origine (copie du scrape CQI jldbc, janvier 2018, MIT) |
| | « The model yields … its probability to be correct » : faux d'après la calibration (`Final_Analysis` §4 : les poids de classe gonflent les classes rares ; ce sont des scores) | « a score per class, used to rank lots » |
| | « only a machine learning pipeline can successfully create a tool that will "replace" those tasting certificates » : contredit le message du projet (le modèle **ordonne** les échantillons, il ne remplace pas la dégustation) | Reformuler |
| | Le résumé annonce que le jeu contextuel aidera à « predict more efficiently » : l'extension marché ne modifie pas le modèle | Aligner sur le résultat réel |
| W5 | Encadrés G1–G2 : ils demandent des « résultats avec et sans les nouvelles variables », ce qui ne correspond plus à l'extension faite (analyse au niveau pays, sans nouvelle variable) | Rédiger d'après la conclusion de `Market_Context.ipynb` + figure `market_quality_price.pdf` |
| W6 | Licence et provenance du dataset absentes (exigées par l'étape 2 de `FullProject.pdf`) | Ajouter dans D1–D4 |

### R1 — `Classification.ipynb` efface `dataset/external/` (critique, vérifié)

La cellule 3 appelle `kagglehub.dataset_download(..., output_dir="./../dataset", force_download=True)`. Avec `force_download=True`, kagglehub 1.0.3 **vide tout le dossier `output_dir`** avant d'y extraire les 2 CSV. Reproduit deux fois : dans la ré-exécution complète, et dans un dossier de test contenant un fichier témoin.

Conséquence : en suivant le README (notebooks dans l'ordre), `dataset/external/` (robustas, FAOSTAT, USDA), `dataset/.gitkeep` et `coffee_clean.csv` disparaissent. `Final_Analysis.ipynb` et `Market_Context.ipynb` plantent ensuite avec `FileNotFoundError: ./../dataset/external/robusta_data_cleaned.csv`, et `scripts/audit_checks.py` aussi. C'est exactement le test d'un correcteur sur une machine propre.

Correction proposée (module d'Azel, à faire valider) : télécharger dans un autre dossier (ou dans le cache par défaut), fixer la version, puis copier les 2 fichiers :

```python
path = kagglehub.dataset_download("abdurrahmanhakanacar/specialty-coffee-quality-and-sensory-profiles-cqi/versions/1")
for name in ["coffee_production_lots.csv", "coffee_sensory_evaluations.csv"]:
    shutil.copy(Path(path) / name, Path("./../dataset") / name)
```

(Ou ne plus télécharger du tout : les CSV sont dans git et identiques à la version 1.) Cette erreur ferait une bonne faille `AI_AUDIT` si l'appel a été écrit avec l'IA.

### R2 — Le zip doit contenir `dataset/`

La structure imposée ne liste que `requirements.txt`, `notebooks/`, `report/`, `ai_governance/`, mais les notebooks lisent `./../dataset/...`. Sans `dataset/` (dont `external/`), seul `Classification.ipynb` peut tourner (il retélécharge). Pour la rubrique « Reproducibility » : mettre `dataset/` dans le zip (≈ 1 Mo), ainsi que `scripts/` et `app/` si on les cite dans le rapport.

---

## 2. Important

| # | Constat | Preuve | Action |
|---|---|---|---|
| T1 | 28 robustas toujours dans le modèle final (22 en train, 6 en test) | `audit_checks.py` §2 | Décision d'équipe ; au minimum D4 + Discussion |
| T2 | 10 lots « United States » avec des régions d'autres pays (6 × Antioquia…) | `audit_checks.py` §2 | Le signaler dans D4 |
| T3 | Le score de test du « même » modèle dépend de la graine **et de l'ordre des lignes** : 0,634 (week 3), 0,602 (refit dans l'ordre d'origine, `Final_Analysis` §8), 0,613 ± 0,012 (10 graines, ordre d'origine), 0,624 ± 0,015 (10 graines, `audit_checks.py`, ordre mélangé) ; min 0,600, max 0,648 | sorties vérifiées | Dans le rapport, citer « 0.60–0.65 selon la graine » plutôt que 0.63 seul, et la CV (0,54) comme estimation principale |
| A1 | **App** : un CSV importé avec `harvest_year` en texte (« 2017/2018 », « TEST ») plante (`ValueError: Cannot use median strategy with non-numeric data`) | testé | Appliquer le même parsing que `Classification.ipynb` dans `clean()` |
| A2 | App, onglet liste : humidité donnée en fraction (0,11) ou altitude en pieds (5000) deviennent `NaN` sans avertissement (les avertissements n'existent que dans l'onglet « un lot ») | testé | Ajouter un message ou une colonne « données suspectes » |
| E1 | `Experiments.ipynb` garde les phrases fausses de la semaine 3 sur le compromis `Commercial`, avec des encadrés « Correction (week 4) » | cellules 40 et 54 | OK pour l'historique ; vérifier que le rapport n'utilise que la version corrigée (E6, `oof_confusion_final.pdf`) |
| P1 | **Le dépôt GitHub est public** et contient `docs/` : les PDF du cours, l'article de Cheng (droit d'auteur) et les audits internes en français (stratégie de note, pénalités) | `gh repo view` → `PUBLIC` ; `git ls-files docs/` | Décision d'équipe : retirer `docs/` de git (`.gitignore`) ou passer le dépôt en privé |

---

## 3. Mineur

| # | Constat | Action |
|---|---|---|
| M1 | Version de Python non fixée : métadonnées 3.12.15 (3 notebooks) et 3.13.7 (`Market_Context`) ; résultats identiques sous 3.13.7 | `.python-version` + une ligne dans le README |
| M2 | `Classification.ipynb` : une sortie contient un chemin absolu de la machine d'Azel ; la cellule 3 a été exécutée hors ordre (`execution_count` 7). Une exécution de haut en bas donne exactement les mêmes sorties | Réexécuter avant le rendu (après R1) |
| M3 | `Classification.ipynb`, cellule 39 : « the `dataset/` folder is not in git » — faux, les CSV sont suivis | Corriger la phrase |
| M4 | `scripts/audit_checks.py` renvoie à `docs/AUDIT_ET_PISTES.md`, absent du zip | Retirer le renvoi si `scripts/` est rendu |
| M5 | Seuils de nettoyage (2800 m, 5–15 %) choisis en regardant tout le jeu, test compris | Dire qu'ils viennent du domaine (déjà noté L8 dans l'audit du 6/12) |
| M6 | `CLAUDE.md` disait que `docs/` n'était pas suivi par git ; c'est faux (erreur reprise de l'ancienne version) | **Corrigé** pendant cet audit |

---

## 4. Ce qui a été vérifié et est en ordre

- **Ré-exécution** : `Classification` (4 s), `Experiments` (109 s), `Final_Analysis`, `Market_Context` → **0 cellule avec une sortie différente** des sorties commitées (hors mesures de temps de `Experiments` §9).
- **Données** : CSV Kaggle retéléchargés identiques ; `coffee_clean.csv` régénéré identique ; 0 lot dont la classe contredit les seuils 80/85 ; 0 `lot_id` dupliqué.
- **Chiffres du rapport** vérifiés : 1046 / 185 / 106 lots ; 12 altitudes > 2800 m ; 31 humidités hors 5–15 % ; 269 altitudes et 270 couleurs manquantes ; somme des notes = total à 0,03 près pour 1333 lots ; médianes d'altitude 1250 / 1350 / 1630 m ; 54 % d'`Exemplary` en Éthiopie ; 72 colonnes après préprocessing.
- **Fuite** : imputer, scaler, encodeur, SMOTE et sélecteurs dans le pipeline ; `total_cup_points` et notes sensorielles exclues (`assert`) ; split avant tout ajustement ; CV imbriquée pour les modèles réglés ; test utilisé une fois (semaine 3, §10) ; `Final_Analysis` uniquement en out-of-fold.
- **Statistiques** : hypothèses nommées, test de normalité et test de repli (`Experiments` §8) ; hypothèses de Spearman et puissance discutées (`Market_Context`).
- **API** : versions de `requirements.txt` installables, `pip check` sans erreur ; signature de `kagglehub.dataset_download` (`output_dir`, `force_download`) conforme à la version 1.0.3 ; aucun avertissement de dépréciation à l'exécution.
- **LAB 6, partie II** : grid search du baseline (§1), bagging / voting / stacking (§6), tableau coût / taille / interprétabilité (§9).
- **App** : démarre, prédit un lot, classe les 268 lots de test, sans exception (`AppTest`).
- **Robustesse** (`audit_checks.py --quick`) : mêmes valeurs que `AI_AUDIT.md` faille 2 (CV groupée 0,529 / 0,422 ; temporel 0,396 / 0,329 ; 28 lots « jumeaux » ; 111 lots de test avec producteur partagé).

---

## 5. Ordre de travail proposé

1. **Gouvernance** (pénalités les plus lourdes) : G4 (déclarer l'IA), G1–G3 (entrées d'Arthur et de Vladimir), G5 (modules), G6, G7.
2. **R1** (bug `kagglehub`) puis réexécuter `Classification.ipynb` (M2, M3).
3. **Rapport** : W4 (phrases fausses), puis les encadrés, puis le résumé (W3), puis le PDF (W2).
4. Décisions d'équipe : robustas (T1), dépôt public (P1), contenu du zip (R2).
5. Si le temps le permet : A1–A2, M1.

---

## 6. Corrections appliquées le 9 décembre (après l'audit)

| # | Correction | Vérification |
|---|---|---|
| R1 | `Classification.ipynb` : téléchargement de la **version 1** dans le cache de kagglehub, puis copie des 2 CSV dans `dataset/` (plus de `output_dir` + `force_download`) ; notebook réexécuté | `dataset/external/` intact ; CSV et `coffee_clean.csv` inchangés (git ne voit aucune différence) ; toutes les sorties identiques sauf la cellule de téléchargement |
| M2 | Sortie du notebook : chemin absolu supprimé (avertissement `TqdmWarning` d'environnement retiré de la sortie) | plus aucun `/home/...` dans le fichier |
| M3 | Phrase « the `dataset/` folder is not in git » retirée | — |
| A1 | App : `harvest_year` en texte → première année à 4 chiffres ; autres colonnes numériques en texte → manquantes | CSV avec « 2017/2018 », « TEST », « 1800m », « n/a » : plus de plantage ; probabilités identiques sur les 268 lots de test |
| A2 | App, onglet liste : colonne `Ignored values` + avertissement quand des valeurs sont ignorées (texte, altitude > 2800 m, humidité hors 5–15 %, ex. 0,11) | `AppTest` sans exception ; 0 valeur ignorée sur les lots de test (déjà nettoyés) |
| W4 | Rapport : 5 phrases fausses corrigées (résumé : extension marché ; introduction : le modèle ordonne, il ne remplace pas ; « 3 of the 4 classes » ; licence CC0 + provenance jldbc au lieu de la note d'utilisabilité ; « a score for each class » au lieu de « probability to be correct ») ; entrée bibliographique `jldbc2018` (auteur et licence vérifiés sur GitHub) | Compilation sans erreur ni `Overfull` (tableau du baseline resserré) ; 9 pages |
| W6 | Licence et provenance du dataset dans le rapport (section 2) et dans `CLAUDE.md` | — |
| G6 | `ai_governance/AI_PROMPT.md` (vide) supprimé | — |
| G7 | Faille 1 passée à « Fixed (report and notebook) » | scorer présent dans `Classification.ipynb` |
| M4 | `scripts/audit_checks.py` ne renvoie plus à `docs/` | — |
| — | Déclaration de cet audit et de ces corrections dans `PROMPT_LOG.md`, « Other AI-assisted content » | — |

**Restent à faire (décisions ou rédaction d'équipe)** : G1–G5 (entrées d'Arthur et de Vladimir, déclaration de l'IA des semaines 3–4, matrice des modules), W1–W3 et W5 (encadrés, résumé final, PDF), R2 (mettre `dataset/` dans le zip), T1 (robustas), T3 (citer 0,60–0,65 pour le test), P1 (dépôt public), M1 (version de Python).

La phrase du résumé sur l'extension marché a été réécrite par l'IA : le résumé entier reste à réécrire par l'équipe à la fin (W3).
