import pandas as pd
from src.features import load_brut
df = load_brut("data/brut/ref-des-medicaments-cnops-2014.csv")
print(f"Dimensions : {df.shape[0]} lignes et {df.shape[1]} colonnes")
print(df.isna().sum())
print(df['PRINCEPS_GENERIQUE'].value_counts())
print(df['TAUX_REMBOURSEMENT'].value_counts())
print(df['PPV'].describe())
print(f"DCI distinct: {df['DCI1'].nunique()}")
