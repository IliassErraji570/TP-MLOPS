import numpy as np, pandas as pd
from sklearn.metrics import f1_score
from xai_commun import m, X, Xte, yte, CAS
print("P(fraude) Mme Benali :", round(m.predict_proba(CAS)[0, 1], 4))
base = f1_score(yte, m.predict(Xte))
print("F1 base:", round(base, 4))
rng = np.random.RandomState(0)
rows = []
for col in X.columns:
    drops = []
    for i in range(10):
        Xp = Xte.copy()
        Xp[col] = rng.permutation(Xp[col].values)
        drops.append(base - f1_score(yte, m.predict(Xp)))
    rows.append({"var": col, "MDI (foret)": m.feature_importances_[list(X.columns).index(col)], "permutation": np.mean(drops), "ecart-type": np.std(drops)})
t = pd.DataFrame(rows).set_index("var").round(3)
print(t.sort_values("permutation", ascending=False).to_string())
