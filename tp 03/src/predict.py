import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import pickle, pandas as pd, os, sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.data import prepare

# charge modèle
with open("models/model.pkl", "rb") as f:
    model = pickle.load(f)

# test sur 5 lignes
df = pd.read_csv("data/brut/medicaments.csv", sep=";", encoding="latin1").head(5)
X, _ = prepare(df)
pred = model.predict(X)
print("Predictions sur 5 medicaments:", pred)
print("0=P Princeps, 1=G Generique")