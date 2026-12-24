# Comparatif TP5

## Reference
- F1: 0.7407
- Modele: LogisticRegression baseline

## FLAML
- 10s: xgboost F1=0.8359 (10.1s) config n_estimators=57...
- 60s: lgbm F1=0.8636 (60.2s) config n_estimators=155...
- 120s: xgboost F1=0.8308 (120.0s)

## Analyse
Le meilleur compromis est 60s avec lgbm. 
Gain +16.5% vs reference. 
Au-delà de 60s, pas d'amélioration significative, risque de sur-apprentissage / exploration aléatoire.

## MLflow
Runs visibles sur http://127.0.0.1:5000
Expérience: tp5-automl