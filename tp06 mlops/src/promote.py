from mlflow.tracking import MlflowClient
c = MlflowClient("http://127.0.0.1:5000")
c.set_registered_model_alias("fraude-h2o", "Production", "1")
print("fraude-h2o v1 -> alias Production OK")
