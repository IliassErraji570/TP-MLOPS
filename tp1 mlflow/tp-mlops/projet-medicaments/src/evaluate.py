import pandas as pd, json, pathlib, joblib
from sklearn.metrics import f1_score, precision_score, recall_score, ConfusionMatrixDisplay
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
test=pd.read_csv('data/prepare/test.csv')
Xte=test.drop(columns='target'); yte=test['target']
model=joblib.load('models/model.joblib')
pred=model.predict(Xte)
f1=f1_score(yte,pred); prec=precision_score(yte,pred); rec=recall_score(yte,pred)
pathlib.Path('reports').mkdir(exist_ok=True)
json.dump({"f1":f1,"precision":prec,"recall":rec}, open('reports/metrics.json','w'), indent=2)
ConfusionMatrixDisplay.from_predictions(yte,pred)
plt.savefig('reports/confusion.png', dpi=120, bbox_inches='tight')
print(f"F1={f1:.4f} prec={prec:.4f} rec={rec:.4f}")
