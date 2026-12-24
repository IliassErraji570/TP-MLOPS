import pandas as pd
import numpy as np
def load_brut(path):
    if path.endswith('.csv'):
        return pd.read_csv(path)
    return pd.read_excel(path)
def build_features(df_raw):
    df = df_raw.copy()
    df['TAUX_NUM'] = pd.to_numeric(df['TAUX_REMBOURSEMENT'].astype(str).str.replace('%',''), errors='coerce').fillna(0.0)
    df['DOSAGE_NUM'] = pd.to_numeric(df['DOSAGE1'], errors='coerce')
    df['DOSAGE_NUM'] = df['DOSAGE_NUM'].fillna(df['DOSAGE_NUM'].median())
    for col in ['PPV','PH','PRIX_BR']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
    df['NB_PAR_DCI'] = df.groupby('DCI1')['DCI1'].transform('count').astype(float)
    df['PRIX_DIFF_PPV_PH'] = (df['PPV'] - df['PH']).astype(float)
    df['PRIX_RATIO_PPV_BR'] = df['PPV'] / df['PRIX_BR'].replace(0, float('nan'))
    df['PRIX_RATIO_PPV_BR'] = df['PRIX_RATIO_PPV_BR'].fillna(1.0).astype(float)
    df['DOSAGE_X_TAUX'] = df['DOSAGE_NUM'] * df['TAUX_NUM']
    features = ['PPV','PH','PRIX_BR','TAUX_NUM','DOSAGE_NUM','NB_PAR_DCI','PRIX_DIFF_PPV_PH','PRIX_RATIO_PPV_BR','DOSAGE_X_TAUX']
    X = df[features].astype(float)
    y = (df['PRINCEPS_GENERIQUE'] == 'G').astype(int)
    return X, y, features
