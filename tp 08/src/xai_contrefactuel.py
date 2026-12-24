import pandas as pd
from xai_commun import m, CAS
print("Original:", CAS.to_dict("records")[0], "->", round(m.predict_proba(CAS)[0,1],4))
for montant in [1200, 800, 500, 300]:
    c = CAS.copy(); c["montant"] = montant
    print(f"montant={montant} nuit=1 -> {round(m.predict_proba(c)[0,1],4)}")
for nuit in [0]:
    c = CAS.copy(); c["nuit"] = nuit
    print(f"montant=1500 nuit={nuit} -> {round(m.predict_proba(c)[0,1],4)}")
c = CAS.copy(); c["montant"] = 500; c["nuit"] = 0
print("montant=500 + nuit=0 ->", round(m.predict_proba(c)[0,1],4))
