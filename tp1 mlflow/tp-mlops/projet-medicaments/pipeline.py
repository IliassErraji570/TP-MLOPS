import mlflow, yaml, json, sys, pandas as pd, joblib
with open('params.yaml') as f: p=yaml.safe_load(f)
mlflow.set_tracking_uri(p['mlflow']['tracking_uri'])
mlflow.set_experiment(p['mlflow']['exp_pipeline'])
seuil=p['validation']['seuil_f1']
with mlflow.start_run(run_name=f"pipeline-{p['entrainement']['algorithme']}") as parent:
    with mlflow.start_run(run_name="prepare", nested=True):
        import src.prepare
        mlflow.log_params({"test_size":p['preparation']['test_size']})
    with mlflow.start_run(run_name="train", nested=True):
        import src.train
        mlflow.log_params({"algorithme":p['entrainement']['algorithme']})
    with mlflow.start_run(run_name="evaluate", nested=True):
        import src.evaluate
        metrics=json.load(open('reports/metrics.json'))
        mlflow.log_metrics(metrics)
    metrics=json.load(open('reports/metrics.json'))
    mlflow.log_params({"algorithme":p['entrainement']['algorithme'],"seuil_f1":seuil})
    mlflow.log_metrics(metrics)
    mlflow.log_artifact('reports/confusion.png')
    mlflow.log_artifact('reports/metrics.json')
    model=joblib.load('models/model.joblib')
    X_example=pd.read_csv('data/prepare/train.csv').drop(columns='target').head(3).astype(float)
    mlflow.sklearn.log_model(model, name="model", input_example=X_example, skops_trusted_types=["sklearn.tree._classes","sklearn.tree._tree.Tree","sklearn.ensemble._gb_losses.CythonLogLoss"])
    print(f"F1={metrics['f1']:.4f} vs seuil {seuil}")
    if metrics['f1'] < seuil:
        mlflow.set_tag("validation","refuse")
        print("REFUS"); sys.exit(1)
    else:
        mlflow.set_tag("validation","accepte")
        mv=mlflow.register_model(f"runs:/{parent.info.run_id}/model", p['mlflow']['model_name'])
        print(f"ACCEPTE version {mv.version}")
