import pandas as pd
df = pd.read_csv("data/brut/medicaments.csv", sep=";", encoding="latin1")
print("Shape:", df.shape)
print(df.isna().sum())
print(df['PRINCEPS_GENERIQUE'].value_counts())
print(df['TAUX_REMBOURSEMENT'].value_counts())