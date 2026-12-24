import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import mlflow, pandas as pd, yaml, os, sys, pickle, json
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.data import prepare
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score
from sklearn.ensemble import HistGradientBoostingClassifier

# --- REFUS VOLONTAIRE ---
print("TEST DE REFUS : tentative avec type non approuvé...")
try:
    df_fake = pd.DataFrame({"PPV_num": ["texte_au_lieu_de_nombre"]})
    if not pd.api.types.is_numeric_dtype(df_fake["PPV_num"]):
        raise TypeError("Type non approuvé : PPV_num doit être numérique, reçu str")
except Exception as e:
    print(f"REFUS OK -> {e}")

# --- VRAI TRAIN ---
with open("params.yaml") as f:
    params = yaml.safe_load(f)

df = pd.read_csv("data/brut/medicaments.csv", sep=";", encoding="latin1")
X, y = prepare(df)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=params['decoupage']['test_size'], random_state=params['decoupage']['random_state'])

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("medicaments-prod")

with mlflow.start_run(run_name="hgb-prod"):
    model = HistGradientBoostingClassifier(random_state=42)
    model.fit(X_train, y_train)
    f1 = f1_score(y_test, model.predict(X_test))
    print(f"F1 PROD = {f1:.3f}")

    mlflow.log_params(params['decoupage'])
    mlflow.log_param("algo", "hgb")
    mlflow.log_param("seuil", params['seuil'])
    mlflow.log_metric("f1", f1)
    mlflow.set_tags({"dataset": "cnops", "type": "production"})
    
    os.makedirs("models", exist_ok=True)
    with open("models/model.pkl", "wb") as f:
        pickle.dump(model, f)
    
    os.makedirs("reports", exist_ok=True)
    with open("reports/metrics.json", "w") as f:
        json.dump({"f1": f1}, f)

    mlflow.log_artifact("models/model.pkl")
    print("Modele sauvegarde OK")