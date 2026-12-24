import time, mlflow, pandas as pd, sys, os
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.data import prepare
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import HistGradientBoostingClassifier

df = pd.read_csv("data/brut/medicaments.csv", sep=";", encoding="latin1")
X, y = prepare(df)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

print(f"TRAIN: {len(X_train)} TEST: {len(X_test)}") # 4437 et 1480

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("medicaments-exploration")

algos = {
    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "knn": make_pipeline(StandardScaler(), KNeighborsClassifier()),
    "tree": DecisionTreeClassifier(max_depth=10, random_state=42),
    "hgb": HistGradientBoostingClassifier(random_state=42)
}

for name, model in algos.items():
    with mlflow.start_run(run_name=name):
        t0 = time.time()
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        f1 = f1_score(y_test, pred)
        print(f"{name} -> F1={f1:.3f}")
        mlflow.log_param("algo", name)
        mlflow.log_param("nb_vars", X.shape[1])
        mlflow.log_metric("f1", f1)
        mlflow.log_metric("precision", precision_score(y_test, pred))
        mlflow.log_metric("recall", recall_score(y_test, pred))
        mlflow.log_metric("duree", time.time()-t0)
        mlflow.set_tags({"dataset": "cnops", "source": "data.gov.ma"})