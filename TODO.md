# TODO — état du projet et reste à faire

*Dernière mise à jour : 6 décembre 2026, soir (Arthur). Fichier de suivi interne, en français, à ne pas mettre dans le zip Moodle.*

Cocher une case = remplacer `[ ]` par `[x]`. Mettre son prénom entre parenthèses quand on prend une tâche.

## Où on en est

| Étape | État |
|---|---|
| Semaine 1 — sujet, dataset, cahier des charges | Fait |
| Semaine 2 — nettoyage, pipeline, baselines (`Classification.ipynb`) | Fait |
| Semaine 3 — 17 modèles, CV imbriquée, test significatif, modèle final (`Experiments.ipynb`) | Fait (figures passées en SciencePlots, résultats inchangés) |
| Semaine 4 — analyse d'erreurs, vue entreprise, robustesse (`Final_Analysis.ipynb`) | Fait |
| App de démo (`app/app.py`, Streamlit) | Fait, testée automatiquement |
| Audit technique (`docs/AUDIT_ET_PISTES.md`, `scripts/audit_checks.py`) | Fait |
| Rapport final | **En cours** dans `report/neurips_2026_human.tex` : résumé (premier jet), introduction, dataset, problème et baseline en partie rédigés ; 33 encadrés restants |
| Gouvernance IA (`ai_governance/`) | **Incomplet** (entrées manquantes, voir plus bas) |
| Soutenance | **À faire** |
| Extension « second dataset » | **À faire** après le rapport |

Résultats principaux (pour s'y retrouver) : forêt aléatoire 0,54 ± 0,05 de macro F1 en CV contre 0,46 ± 0,03 pour le baseline ; 0,63 sur le test ; mais ≈ 0,53 quand aucun producteur n'est partagé entre train et test, et ≈ 0,39 sur les années 2016–2018 (voir `Final_Analysis.ipynb` section 8).

---

## 1. Rapport (priorité 1)

Fichier de travail : `report/neurips_2026_human.tex` (copie rédigée du squelette `report/rapport_human.tex`). Une fiche par encadré orange dans `report/FICHES_REDACTION.md` (où trouver les infos, chiffres clés, pièges). Figures et tableaux de résultats déjà en place. `report/neurips_2026.tex` = ancienne version rédigée par l'IA, à garder seulement comme référence.

- [x] Résumé `[R0]` — premier jet (à reprendre en dernier avec les résultats)
- [x] Introduction `[I1]`–`[I2]`
- [ ] Introduction `[I3]`–`[I4]`
- [x] Dataset `[D1]`–`[D3]`
- [ ] Dataset `[D4]` (mentionner les 28 robustas et les pays mal étiquetés)
- [x] Problème `[P1]`–`[P5]`, baseline `[B1]`–`[B2]`
- [ ] Baseline `[B3]`–`[B4]`
- [ ] Expériences `[E1]`–`[E8]` (utiliser le modèle final, **pas** `oof_confusion.pdf`)
- [ ] Analyse d'erreurs `[A0]`–`[A5]`
- [ ] Vue entreprise `[M1]`–`[M5]` (+ capture d'écran de l'app dans `report/figures/app.png`) : l'app est maintenant un outil de **tri** (priorité + rang « top X % »), plus de classe prédite
- [ ] Discussion `[X1]`–`[X5]` — **inclure la robustesse** : producteurs partagés, validation temporelle, graine, robustas (`Final_Analysis.ipynb` section 8)
- [ ] Conclusion `[C1]`
- [ ] Annexe cahier des charges `[S0]`
- [ ] Plus aucun `\afaire` dans le fichier
- [ ] Compiler sur Overleaf (dossier `report/` complet : `.tex`, `neurips_2026.sty`, `figures/`), relire en entier, vérifier la longueur
- [x] Exporter le rapport : `rendu/Group_Belloc_Ouabdesselam_Pautras_Varenne-Welnovski_DS_Project/report/Report_Group_Belloc_Ouabdesselam_Pautras_Varenne-Welnovski.pdf` (pas de numéro de groupe : noms de famille à la place)

## 2. Gouvernance IA (obligatoire, sinon pénalités)

Règles : 4–6 entrées dans `PROMPT_LOG.md` et ≥ 4 failles dans `AI_AUDIT.md`, **au moins 1 de chaque par étudiant** (sinon −2 pts individuels) ; tout usage substantiel de l'IA doit être déclaré (sinon −4 pts pour le groupe).

- [x] **Arthur** — `PROMPT_LOG.md` entrée 2 (retrait des robustas partout, 9 déc.) + lignes « Other AI-assisted content » (semaine 4, corrections du rapport, app, gouvernance)
- [x] **Arthur** — faille 2 vérifiée (`audit_checks.py --quick`) + mise à jour après le retrait des robustas
- [x] **Azel** — module rempli pour l'entrée 1 ; faille 1 « Fixed »
- [ ] **Azel** — vérifier et compléter la ligne « Experiments.ipynb / section 4 » ajoutée dans « Other AI-assisted content » de `PROMPT_LOG.md`
- [x] **Thomas** — entrée 3 + faille 3 (modules remplis)
- [ ] **Vladimir** — faille 4 (déjà rédigée, « trouvée par Arthur, vérifiée et rédigée par Vladimir ») : **relancer la vérification** (`Experiments.ipynb` §7 et §10, `Final_Analysis.ipynb` §0 et §5), contrôler chaque chiffre, retirer l'avertissement « Status of this entry »
- [ ] **Vladimir** — entrée 4 de `PROMPT_LOG.md` : la faire **lui-même** (tâche décrite dans l'entrée : rédiger D4 et B3 avec l'IA, prompt brut puis contraint, vérification des chiffres). On ne peut pas l'écrire à sa place : une entrée décrit des prompts réellement écrits par l'auteur
- [x] `CONTRIBUTIONS.md` : 4 modules (1 Vladimir données, 2 Azel modèles, 3 Arthur analyse d'erreurs, 4 Thomas outil + marché), sections du rapport par module, colonne « Built by » honnête → **à valider en équipe**

## 3. Code et données (avant le rendu)

- [x] Robustas : **retirés partout** (9 déc.) dans `Classification.ipynb`, même découpage (1047 train / 262 test) ; les 4 notebooks réexécutés ; rapport (chiffres, tableaux), `FICHES_REDACTION.md`, `AI_AUDIT.md` (failles 1–2), `CLAUDE.md` et l'app mis à jour. Modèle final inchangé (`max_depth=10`) : CV imbriquée 0,527 ± 0,052, test 0,621 → **le dire dans D4 et la Discussion** (le test a été réévalué une fois sur les mêmes lots moins 6 robustas)
- [x] Réexécuter `Classification.ipynb` (ses sorties contiennent encore les chemins de la machine d'Azel et Python 3.14)
- [x] Fixer la version de Python (`.python-version` avec 3.12) et la mentionner dans le README
- [x] Fixer la version du dataset Kaggle dans `Classification.ipynb` (ou ne plus retélécharger : les CSV sont dans git)
- [x] Mettre à jour `CLAUDE.md` (semaine 3 et 4 faites, nouveaux fichiers, `ai_governance/` existe)
- [x] Commit sur la branche `feat/week_4` et push
- [x] (PR #6 mergée le 7 déc.) Ouvrir la pull request `feat/week_4` → `main` et la faire relire (fichiers nouveaux : `app/`, `scripts/`, `dataset/external/`, `docs/AUDIT_ET_PISTES.md`, `notebooks/Final_Analysis.ipynb`, `report/rapport_human.tex`, `report/FICHES_REDACTION.md`, nouvelles figures, `TODO.md`)

## 4. Soutenance (6 pts individuels : 3 min par personne)

- [ ] Slides (problème, données, protocole, résultats, analyse d'erreurs, usage en entreprise + démo de l'app)
- [ ] Chacun sait expliquer chaque fonction, hyperparamètre et appel de librairie de **son** module
- [ ] Préparer les questions « what-if » : dérive temporelle (0,39 sur 2016–2018), valeurs aberrantes (altitudes en pieds), hypothèses violées (normalité du test t corrigé, indépendance des lots d'un même producteur), p-value, fuite en CV, compromis précision/rappel
- [ ] Répétition chronométrée

## 5. Rendu Moodle

- [ ] Archive `Group_Belloc_Ouabdesselam_Pautras_Varenne-Welnovski_DS_Project.zip` :
  - `requirements.txt`
  - `notebooks/` (les 3 notebooks, chemins relatifs) ; ajouter `app/` et `scripts/` si on les rend
  - `report/Report_Group_Belloc_Ouabdesselam_Pautras_Varenne-Welnovski.pdf`
  - `ai_governance/CONTRIBUTIONS.md`, `PROMPT_LOG.md`, `AI_AUDIT.md`
- [ ] Ne **pas** mettre : `TODO.md`, `docs/AUDIT_ET_PISTES.md`, `report/FICHES_REDACTION.md` (documents internes en français)
- [ ] Vérifier que le zip s'exécute sur une machine propre (`pip install -r requirements.txt`, puis les notebooks dans l'ordre)

## 6. Aller plus loin : second dataset (après le rapport)

Détails, liens vérifiés et pièges : `docs/AUDIT_ET_PISTES.md` section 12. Section du rapport prévue : « Going Further » (`[G1]`, `[G2]` dans `rapport_human.tex`).

- [x] (Thomas, 9 déc. : marché FAOSTAT + USDA au niveau pays, `Market_Context.ipynb`) Choisir le jeu (recommandation dans l'ordre) :
  1. jldbc (source d'origine) : retirer ou marquer les robustas, unité d'altitude, laboratoire de gradage, taille du lot (≈ 1 jour)
  2. CQI 2022–2023 (Kaggle `fatihb/coffee-quality-data-cqi`) comme **test temporel externe**, jamais en entraînement (2–3 jours)
  3. Climat pays-année CRU CY v4.09 + FAOSTAT pour Taiwan (1–2 jours)
- [x] Nouveau notebook d'extension, jointure documentée (table de correspondance des pays, année de récolte ou `grading_year − 1`)
- [x] ~~Évaluer avec et sans les nouvelles variables~~ : abandonné, les données marché ne sont pas des variables du modèle (une valeur par pays, déjà portée par le one-hot du pays)
- [ ] Rédiger `[G1]`, `[G2]` ; nouvelle entrée `PROMPT_LOG` si l'IA est utilisée

## 7. Améliorations possibles (optionnel, niveau « industriel »)

Voir `docs/AUDIT_ET_PISTES.md` sections 10 et 11. Les plus utiles :

- [ ] Factoriser le préprocessing (copié dans 3 notebooks + l'app) dans un module `src/`
- [ ] Tests `pytest` (règles de nettoyage, absence de fuite, déterminisme) et validation des entrées de l'app (`harvest_year` en texte libre dans un CSV importé)
- [ ] Tester l'approche ordinale (prédire les points puis découper : 0,551 en CV simple, à confirmer en CV imbriquée et groupée)
- [ ] Calibration des probabilités et seuils fixés selon les coûts d'un acheteur
