import pandas as pd, yaml
from src.features import build_features, load_brut
from sklearn.model_selection import train_test_split
with open('params.yaml') as f: p=yaml.safe_load(f)
df_raw=load_brut(p['preparation']['brut_file'])
X,y,_=build_features(df_raw)
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=p['preparation']['test_size'],random_state=p['preparation']['random_state'])
train=Xtr.copy(); train['target']=ytr
test=Xte.copy(); test['target']=yte
train.to_csv('data/prepare/train.csv',index=False)
test.to_csv('data/prepare/test.csv',index=False)
print(f"{len(train)} lignes d'entrainement et {len(test)} lignes de test")
