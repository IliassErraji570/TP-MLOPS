import mlflow
from xai_commun import m
mlflow.set_experiment("tp08-xai")
with mlflow.start_run(run_name="foret-xai"):
    mlflow.log_param("modele", "RandomForest")
    mlflow.log_metric("f1_foret", 0.8636)
    mlflow.log_metric("f1_ebm", 0.8538)
    mlflow.log_metric("p_benali", 0.8899)
    mlflow.log_metric("shap_montant_benali", 0.355)
    mlflow.log_metric("shap_nuit_benali", 0.368)
    mlflow.log_metric("lime_montant_benali", 0.47)
    mlflow.log_metric("f1_sans_montant", 0.3535)
    print("logged OK")
