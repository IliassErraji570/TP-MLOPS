from lime.lime_tabular import LimeTabularExplainer
from xai_commun import m, Xtr, CAS
ex = LimeTabularExplainer(Xtr.values, feature_names=list(Xtr.columns), class_names=["non-fraude","fraude"], mode="classification", random_state=0)
exp = ex.explain_instance(CAS.values[0], m.predict_proba, num_features=4)
print("P(fraude) Benali:", round(m.predict_proba(CAS)[0,1],4))
for f, w in exp.as_list():
    print(f"{f:25} {round(w,3)}")
