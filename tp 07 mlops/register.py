import mlflow
from mlflow import MlflowClient
mlflow.set_tracking_uri('http://127.0.0.1:5000')
# trouve automatiquement le meilleur F1
df = mlflow.search_runs(experiment_names=['tp1-decouverte'], order_by=['metrics.f1_test DESC'])
RUN_ID = df.iloc[0]['run_id']
print(f'Meilleur run: {RUN_ID} avec F1={df.iloc[0]["metrics.f1_test"]}')
mv = mlflow.register_model(f'runs:/{RUN_ID}/model', 'fraude-tp1')
MlflowClient().set_registered_model_alias('fraude-tp1', 'production', mv.version)
print('version', mv.version, 'promue en production')
