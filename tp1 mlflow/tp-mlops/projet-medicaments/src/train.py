import pandas as pd, yaml, pathlib, joblib
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
with open('params.yaml') as f: p=yaml.safe_load(f)
train=pd.read_csv('data/prepare/train.csv')
Xtr=train.drop(columns='target'); ytr=train['target']
algo=p['entrainement']['algorithme']; hp=p['entrainement']['hyperparametres'].get(algo,{})
def get_model(name,hp):
    if name=='logistic': return make_pipeline(StandardScaler(), LogisticRegression(**hp))
    if name=='knn': return make_pipeline(StandardScaler(), KNeighborsClassifier(**hp))
    if name=='decision_tree': return DecisionTreeClassifier(random_state=42,**hp)
    if name=='gradient_boosting': return GradientBoostingClassifier(random_state=42,**hp)
    if name=='svc': return make_pipeline(StandardScaler(), SVC(**hp))
    if name=='naive_bayes': return GaussianNB(**hp)
    raise ValueError(name)
model=get_model(algo,hp); model.fit(Xtr,ytr)
pathlib.Path('models').mkdir(exist_ok=True)
joblib.dump(model,'models/model.joblib')
print(f"Modele {algo} entraine")
