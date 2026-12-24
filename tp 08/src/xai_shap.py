import shap, numpy as np, pandas as pd
from xai_commun import m, X, Xte, CAS
ex = shap.TreeExplainer(m)
sv_te = ex.shap_values(Xte)
sv_cas = ex.shap_values(CAS)
# shap 0.54 -> (n, features, classes), on prend classe 1
if sv_te.ndim == 3: sv_te = sv_te[:, :, 1]
if sv_cas.ndim == 3: sv_cas = sv_cas[:, :, 1]
if isinstance(sv_te, list): sv_te = sv_te[1]
if isinstance(sv_cas, list): sv_cas = sv_cas[1]
print("SHAP global (mean |SHAP|):")
print(pd.Series(np.abs(sv_te).mean(0), index=X.columns).sort_values(ascending=False).round(3).to_string())
print("\nSHAP Mme Benali:")
print(pd.Series(np.round(sv_cas[0], 3), index=X.columns).to_string())
print("base_value classe 1:", round(float(np.array(ex.expected_value).flatten()[1]), 3))
print("somme SHAP + base =", round(float(np.array(ex.expected_value).flatten()[1] + sv_cas[0].sum()), 3), "-> proba log-odds, pas 0.8899 direct car SHAP est en log-odds")
