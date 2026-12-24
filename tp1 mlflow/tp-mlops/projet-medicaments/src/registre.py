import mlflow, yaml, pandas as pd
from mlflow import MlflowClient
with open('params.yaml') as f: p=yaml.safe_load(f)
mlflow.set_tracking_uri(p['mlflow']['tracking_uri'])
c=MlflowClient()
all_v=c.search_model_versions(f"name='{p['mlflow']['model_name']}'")
print(f"{len(all_v)} versions")
for v in sorted(all_v, key=lambda x: int(x.version)):
    print(f"v{v.version} alias {v.aliases}")
exp=mlflow.get_experiment_by_name(p['mlflow']['exp_pipeline'])
runs=mlflow.search_runs([exp.experiment_id], order_by=['metrics.f1 DESC'])
if not runs.empty:
    best_run=runs.iloc[0]['run_id']
    for v in all_v:
        if v.run_id==best_run:
            c.set_registered_model_alias(p['mlflow']['model_name'],'production', int(v.version))
            print(f"production -> v{v.version} F1 {runs.iloc[0]['metrics.f1']:.4f}")
            break
if len(all_v)>=2:
    other=[v for v in all_v if 'production' not in v.aliases]
    if other:
        c.set_registered_model_alias(p['mlflow']['model_name'],'staging', int(other[0].version))
        print(f"staging -> v{other[0].version}")
X=pd.DataFrame([{ 'PPV':65.4,'PH':40.0,'PRIX_BR':65.4,'TAUX_NUM':70.0,'DOSAGE_NUM':500.0,'NB_PAR_DCI':8.0,'PRIX_DIFF_PPV_PH':25.4,'PRIX_RATIO_PPV_BR':1.0,'DOSAGE_X_TAUX':35000.0 }])
print("pred prod:", mlflow.pyfunc.load_model(f"models:/{p['mlflow']['model_name']}@production").predict(X))
