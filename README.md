# TP MLOps / MLflow

Ensemble des travaux pratiques du module MLOps. Chaque dossier contient le code, les preuves
(captures, sorties de commandes) et, selon le TP, un compte rendu.

| Dossier | Contenu |
|---|---|
| `tp1 mlflow/` | TP 1 : premiers pas MLflow, projet `tp-mlops` (DVC) |
| `tp02mlflow/` | TP 2 : MLflow |
| `tp 03/` | TP 3 : pipeline DVC (données médicaments, `dvc.yaml`, `params.yaml`, métriques) |
| `tp04 mlflow/` | TP 4 : atelier Git (historique complet : https://github.com/IliassErraji570/atelier-git) |
| `tp05mlops/` | TP 5 : AutoML (FLAML) contre modèle de référence |
| `tp06 mlops/` | TP 6 : AutoML FLAML / H2O, promotion du modèle, application |
| `tp 07 mlops/` | TP 7 : MLOps |
| `tp 08/` | TP 8 : MLOps |
| `tp 09mlops/` | TP 9 : conteneur Docker et déploiement Kubernetes (kind) de l'API de fraude, `COMPTE_RENDU.md` |
| `tp 10/` | TP 10 : API REST Flask / FastAPI, sécurisation, conteneur, `tp10-api/compte-rendu-tp10.md` |
| `tp 11/` | TP 11 : applications web (Flask, Django) et mobile (React Native) pour le modèle, `compte-rendu-tp11.md` |

## Non inclus dans le dépôt (voir `.gitignore`)
- environnements virtuels (`venv/`, `.venv/`, `orange-env/`) et `node_modules/` : à recréer avec
  `pip install -r requirements.txt` ou `npm install` ;
- secrets : fichiers `.env` et certificats (`certs/`). Chaque TP explique comment les recréer ;
- suivi MLflow et DVC régénérable (`mlruns/`, `mlartifacts/`, `mlflow.db`, cache DVC) et bases locales (`db.sqlite3`).
