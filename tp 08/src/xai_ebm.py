from interpret.glassbox import ExplainableBoostingClassifier
from sklearn.metrics import f1_score
from xai_commun import m, Xtr, Xte, ytr, yte
ebm = ExplainableBoostingClassifier(random_state=0)
ebm.fit(Xtr, ytr)
print("F1 foret:", round(f1_score(yte, m.predict(Xte)), 4))
print("F1 EBM  :", round(f1_score(yte, ebm.predict(Xte)), 4))
print("\nImportances EBM (mean |score|):")
print(ebm.explain_global().data()["names"])
print([round(x,3) for x in ebm.explain_global().data()["scores"]])
