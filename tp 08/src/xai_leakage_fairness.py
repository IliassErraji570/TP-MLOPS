from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from xai_commun import Xtr, Xte, ytr, yte
for cols in [["montant","anciennete","freq_24h","nuit"], ["anciennete","freq_24h","nuit"], ["montant"]]:
    mm = RandomForestClassifier(n_estimators=200, random_state=0, n_jobs=-1).fit(Xtr[cols], ytr)
    print(f"sans {cols} -> F1 = {round(f1_score(yte, mm.predict(Xte[cols])),4)}")
# Equite simple : F1 par nuit / par anciennete
import pandas as pd
from xai_commun import m
pred = m.predict(Xte)
for g, mask in [("nuit=0", Xte["nuit"]==0), ("nuit=1", Xte["nuit"]==1), ("anciennete<15", Xte["anciennete"]<15), ("anciennete>=15", Xte["anciennete"]>=15)]:
    print(f"{g:18} F1={round(f1_score(yte[mask], pred[mask]),4)} n={mask.sum()}")
