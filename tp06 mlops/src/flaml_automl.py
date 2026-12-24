import pandas as pd, mlflow, mlflow.sklearn
from flaml import AutoML
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score
df = pd.read_csv("data/transactions.csv")
X, y = df.drop(columns="fraude"), df["fraude"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
automl = AutoML()
automl.fit(Xtr, ytr, task="classification", time_budget=60, estimator_list=["lgbm","xgboost","rf"], metric="f1", seed=42)
pred = automl.predict(Xte)
f1 = f1_score(yte, pred)
print("FLAML meilleur :", automl.best_estimator, "| F1 =", round(f1,4))
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp6-automl-deploiement")
with mlflow.start_run(run_name="flaml-60s"):
    mlflow.log_params({"outil":"flaml","meilleur":automl.best_estimator})
    mlflow.log_metric("f1", f1)
    mlflow.sklearn.log_model(automl.model, name="model", input_example=Xte.head(3), registered_model_name="fraude-flaml")
