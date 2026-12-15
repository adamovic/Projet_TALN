# TP10 TALN — Classification de sentiment avec un LSTM

Projet de 5ᵉ année Intelligence Artificielle & Data à l'EMSI : réalisation du TP10 et comparaison aux résultats du TP8. L'énoncé original, son notebook et les PDF fournis restent à la racine.

## Organisation

- `TP10_complete.ipynb` : notebook du professeur complété, exécuté et annoté ; livrable principal.
- `avis_tp8.csv`, `scores_tp8.csv` : reconstitution des fichiers attendus à partir des PDF fournis. L'ordre des avis a été conservé ; 500 lignes, classes équilibrées, premier avis de test, vocabulaire de 339 entrées et longueur maximale 20 sont vérifiés. Ces invariants ne garantissent pas une copie identique caractère par caractère aux CSV originaux.
- `scores_tp10.csv` : scores du TP8 issus du PDF et résultats calculés pour le LSTM.
- `resultats/` : figures calculées, données d'analyse, mesures JSON et export HTML du notebook exécuté.
- `rapport/` : compte rendu Word et PDF ; la version PDF est produite indépendamment à partir du contenu Word et peut avoir une pagination différente.
- `src/` : reconstitution et préparation, exécution, finalisation du notebook et création du rapport.
- `GUIDE_SOUTENANCE.md` : notions, résultats et limites à expliquer à l'oral.

## Installation et exécution

Dans PowerShell, à la racine du projet :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name tp10
python src/executer_tp.py
```

Le notebook charge les CSV depuis la racine et enregistre ses figures dans `resultats/`. Le script l'exécute en entier et échoue si une cellule produit une erreur ou si une vérification affiche ❌. Pour l'ouvrir interactivement, installer JupyterLab (`python -m pip install jupyterlab`), puis lancer `jupyter lab TP10_complete.ipynb` depuis la racine ; utiliser le noyau Python de l'environnement. Le notebook peut fonctionner sur CPU ; un GPU CUDA compatible est utilisé automatiquement s'il est disponible.

Pour reconstruire les CSV et générer une nouvelle copie à compléter, `python src/preparer_tp.py` écrase `TP10_complete.ipynb` : conserver d'abord une copie du notebook exécuté. Les réponses rédigées et la rédaction du rapport reflètent l'exécution livrée ; les actualiser si de nouvelles versions ou un autre appareil produisent des chiffres différents. `src/finaliser_notebook.py` contient les réponses de l'exécution livrée, et ne doit pas être utilisé pour attribuer ces valeurs à un autre calcul sans vérification.

## Résultats observés

- Exécution sur CPU avec PyTorch 2.10, graines fixées ; les 38 cellules de code se sont exécutées sans erreur et aucune vérification du professeur n'a échoué.
- Quatre époques retenues selon la perte de validation minimale de 0,357 ; 11 890 paramètres.
- Test : exactitude 0,840, précision macro 0,846, rappel macro 0,840, F1 macro 0,839 ; matrice [[58, 17], [7, 68]] dans l'ordre pos/neg.
- CV 5 plis : F1 macro 0,852 ± 0,022. Cinq graines sur le même test : 0,846 ± 0,017.
- Les modèles TF-IDF du TP8 affichent de meilleurs F1 sur le test fourni. Le tableau TP8 a été repris du PDF, sans réentraîner ces modèles ici.

Le vocabulaire de la validation a été construit à partir du train entier conformément à l'énoncé, avant le découpage interne. Les graines et les variantes exploratoires réutilisent le même test ; elles ne constituent pas des évaluations indépendantes. Les figures et sorties du notebook sont réelles, mais les captures d'écran demandées n'ont pas pu être créées automatiquement.
