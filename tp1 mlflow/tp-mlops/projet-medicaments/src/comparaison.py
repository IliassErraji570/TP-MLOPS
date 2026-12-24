import mlflow, time, pandas as pd, yaml
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, precision_score, recall_score
from src.features import build_features, load_brut
with open('params.yaml') as f: params = yaml.safe_load(f)
mlflow.set_tracking_uri(params['mlflow']['tracking_uri'])
mlflow.set_experiment(params['mlflow']['exp_exploration'])
df_raw = load_brut(params['preparation']['brut_file'])
X,y,_ = build_features(df_raw)
Xtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.25,random_state=42)
algos = {
 "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=500)),
 "knn": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7)),
 "decision_tree": DecisionTreeClassifier(max_depth=10, random_state=42),
 "gradient_boosting": GradientBoostingClassifier(n_estimators=150, max_depth=5, learning_rate=0.1, random_state=42),
 "svc": make_pipeline(StandardScaler(), SVC(C=1.0)),
 "naive_bayes": GaussianNB(),
}
for name,model in algos.items():
    with mlflow.start_run(run_name=name):
        t0=time.time(); model.fit(Xtr,ytr); dur=time.time()-t0
        pred=model.predict(Xte)
        f1=f1_score(yte,pred); prec=precision_score(yte,pred); rec=recall_score(yte,pred)
        print(f"{name}: F1={f1:.4f} prec={prec:.4f} rec={rec:.4f}")
        mlflow.log_params({"algorithme":name,"nb_variables":X.shape[1]})
        mlflow.log_metrics({"f1":f1,"precision":prec,"recall":rec,"duree_sec":dur})
        mlflow.set_tags({"jeu_de_donnees":"cnops 2014","source":"data.gov.ma"})
