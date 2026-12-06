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
- [ ] Vue entreprise `[M1]`–`[M5]` (+ capture d'écran de l'app dans `report/figures/app.png`)
- [ ] Discussion `[X1]`–`[X5]` — **inclure la robustesse** : producteurs partagés, validation temporelle, graine, robustas (`Final_Analysis.ipynb` section 8)
- [ ] Conclusion `[C1]`
- [ ] Annexe cahier des charges `[S0]`
- [ ] Plus aucun `\afaire` dans le fichier
- [ ] Compiler sur Overleaf (dossier `report/` complet : `.tex`, `neurips_2026.sty`, `figures/`), relire en entier, vérifier la longueur
- [ ] Exporter en `report/Report_Group_XX.pdf` (remplacer XX par notre numéro de groupe ; attention, `.gitignore` exclut `report/*.pdf` → l'ajouter directement au zip)

## 2. Gouvernance IA (obligatoire, sinon pénalités)

Règles : 4–6 entrées dans `PROMPT_LOG.md` et ≥ 4 failles dans `AI_AUDIT.md`, **au moins 1 de chaque par étudiant** (sinon −2 pts individuels) ; tout usage substantiel de l'IA doit être déclaré (sinon −4 pts pour le groupe).

- [ ] **Arthur** — `PROMPT_LOG.md` entrée 2 : audit technique / semaine 4 (blocs prêts à adapter dans l'historique de la session de Claude Code)
- [ ] **Arthur** — relire la faille 2 de `AI_AUDIT.md` (fuite de groupe, rédigée comme brouillon) et relancer `python scripts/audit_checks.py --quick` pour vérifier les chiffres
- [ ] **Azel** — vérifier la faille 1 (le scorer `Commercial recall` est déjà dans le notebook : passer le statut à « Fixed ») et indiquer le module de l'entrée 1
- [ ] **Azel** — déclarer l'usage de l'IA pour `Experiments.ipynb` et la section 4 du rapport (aujourd'hui non déclaré : risque −4 pts)
- [ ] **Thomas** — 1 entrée `PROMPT_LOG` + 1 faille `AI_AUDIT`
- [ ] **Vladimir** — 1 entrée `PROMPT_LOG` + 1 faille `AI_AUDIT`
- [ ] Failles disponibles à attribuer (déjà trouvées, à rédiger) : la semaine 3 analysait une forêt `max_depth=None` au lieu du modèle final (conclusion fausse sur le rappel `Commercial`) ; le commit `0628ba6` a effacé le §2.1 du rapport ; robustas mélangés aux arabicas ; score de test dépendant de la graine (0,634 = un seul tirage parmi 0,60–0,65)
- [ ] `CONTRIBUTIONS.md` : matrice des 4 modules (1 responsable chacun), tableau des entrées par étudiant, `LainD` = Arthur, décrire le commit « minor work changes »

## 3. Code et données (avant le rendu)

- [ ] Décider : retirer les 28 robustas du modèle final, ou seulement le signaler dans le rapport (recommandé au minimum : le signaler)
- [ ] Réexécuter `Classification.ipynb` (ses sorties contiennent encore les chemins de la machine d'Azel et Python 3.14)
- [ ] Fixer la version de Python (ex. `.python-version` avec 3.12) et la mentionner dans le README
- [ ] Fixer la version du dataset Kaggle dans `Classification.ipynb` (ou ne plus retélécharger : les CSV sont dans git)
- [ ] Mettre à jour `CLAUDE.md` (semaine 3 et 4 faites, nouveaux fichiers, `ai_governance/` existe)
- [x] Commit sur la branche `feat/week_4` et push
- [ ] Ouvrir la pull request `feat/week_4` → `main` et la faire relire (fichiers nouveaux : `app/`, `scripts/`, `dataset/external/`, `docs/AUDIT_ET_PISTES.md`, `notebooks/Final_Analysis.ipynb`, `report/rapport_human.tex`, `report/FICHES_REDACTION.md`, nouvelles figures, `TODO.md`)

## 4. Soutenance (6 pts individuels : 3 min par personne)

- [ ] Slides (problème, données, protocole, résultats, analyse d'erreurs, usage en entreprise + démo de l'app)
- [ ] Chacun sait expliquer chaque fonction, hyperparamètre et appel de librairie de **son** module
- [ ] Préparer les questions « what-if » : dérive temporelle (0,39 sur 2016–2018), valeurs aberrantes (altitudes en pieds), hypothèses violées (normalité du test t corrigé, indépendance des lots d'un même producteur), p-value, fuite en CV, compromis précision/rappel
- [ ] Répétition chronométrée

## 5. Rendu Moodle

- [ ] Archive `Group_XX_DS_Project.zip` :
  - `requirements.txt`
  - `notebooks/` (les 3 notebooks, chemins relatifs) ; ajouter `app/` et `scripts/` si on les rend
  - `report/Report_Group_XX.pdf`
  - `ai_governance/CONTRIBUTIONS.md`, `PROMPT_LOG.md`, `AI_AUDIT.md`
- [ ] Ne **pas** mettre : `TODO.md`, `docs/AUDIT_ET_PISTES.md`, `report/FICHES_REDACTION.md` (documents internes en français)
- [ ] Vérifier que le zip s'exécute sur une machine propre (`pip install -r requirements.txt`, puis les notebooks dans l'ordre)

## 6. Aller plus loin : second dataset (après le rapport)

Détails, liens vérifiés et pièges : `docs/AUDIT_ET_PISTES.md` section 12. Section du rapport prévue : « Going Further » (`[G1]`, `[G2]` dans `rapport_human.tex`).

- [ ] Choisir le jeu (recommandation dans l'ordre) :
  1. jldbc (source d'origine) : retirer ou marquer les robustas, unité d'altitude, laboratoire de gradage, taille du lot (≈ 1 jour)
  2. CQI 2022–2023 (Kaggle `fatihb/coffee-quality-data-cqi`) comme **test temporel externe**, jamais en entraînement (2–3 jours)
  3. Climat pays-année CRU CY v4.09 + FAOSTAT pour Taiwan (1–2 jours)
- [ ] Nouveau notebook d'extension, jointure documentée (table de correspondance des pays, année de récolte ou `grading_year − 1`)
- [ ] Évaluer avec la CV groupée par producteur (code de `Final_Analysis.ipynb` section 8) et/ou le test temporel ; comparer avec et sans les nouvelles variables
- [ ] Rédiger `[G1]`, `[G2]` ; nouvelle entrée `PROMPT_LOG` si l'IA est utilisée

## 7. Améliorations possibles (optionnel, niveau « industriel »)

Voir `docs/AUDIT_ET_PISTES.md` sections 10 et 11. Les plus utiles :

- [ ] Factoriser le préprocessing (copié dans 3 notebooks + l'app) dans un module `src/`
- [ ] Tests `pytest` (règles de nettoyage, absence de fuite, déterminisme) et validation des entrées de l'app (`harvest_year` en texte libre dans un CSV importé)
- [ ] Tester l'approche ordinale (prédire les points puis découper : 0,551 en CV simple, à confirmer en CV imbriquée et groupée)
- [ ] Calibration des probabilités et seuils fixés selon les coûts d'un acheteur
