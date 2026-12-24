import pandas as pd

def parse_fr(x):
    if pd.isna(x) or str(x).strip() in ["-",""]:
        return 0.0
    return float(str(x).replace(" ","").replace("\xa0","").replace(",","."))

def prepare(df):
    d = df.copy()
    d['PPV_num'] = d['PPV'].apply(parse_fr)
    d['PH_num'] = d['PH'].apply(parse_fr)
    d['PRIX_BR_num'] = d['PRIX_BR'].apply(parse_fr)
    d['DOSAGE1_num'] = pd.to_numeric(d['DOSAGE1'], errors='coerce')
    d['DOSAGE1_num'] = d['DOSAGE1_num'].fillna(d['DOSAGE1_num'].median())
    d['TAUX_num'] = d['TAUX_REMBOURSEMENT'].str.replace("%","").astype(float)

    # 2 variables construites obligatoires + 3 bonus
    d['nb_meme_dci'] = d.groupby('DCI1')['DCI1'].transform('count')
    d['prix_moyen_dci'] = d.groupby('DCI1')['PPV_num'].transform('mean')
    d['ecart_prix_moyen'] = d['PPV_num'] - d['prix_moyen_dci']
    d['ratio_prix_br_ppv'] = d['PRIX_BR_num'] / (d['PPV_num'] + 1)
    d['ph_ppv_diff'] = d['PPV_num'] - d['PH_num']

    d['cible'] = (d['PRINCEPS_GENERIQUE']=="G").astype(int)

    cols = ['PPV_num','PH_num','PRIX_BR_num','DOSAGE1_num','TAUX_num','nb_meme_dci','prix_moyen_dci','ecart_prix_moyen','ratio_prix_br_ppv','ph_ppv_diff']
    for c in cols: d[c] = d[c].astype(float)
    return d[cols], d['cible']