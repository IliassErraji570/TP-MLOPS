import joblib, pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
ROOT = Path(__file__).resolve().parent.parent
m = joblib.load(ROOT / "models/model.pkl")
df = pd.read_csv(ROOT / "data/transactions.csv")
X, y = df.drop(columns="fraude"), df["fraude"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
CAS = pd.DataFrame([{"montant": 1800.0, "anciennete": 30, "freq_24h": 4, "nuit": 1}])
