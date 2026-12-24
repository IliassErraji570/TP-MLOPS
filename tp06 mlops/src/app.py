import pandas as pd, mlflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")
from flask import Flask, request, jsonify
app = Flask(__name__)
model = mlflow.pyfunc.load_model("models:/fraude-h2o@Production")
print("MODELE CHARGE OK", flush=True)
@app.route("/invocations", methods=["POST"])
def inv():
    j = request.get_json()
    df = pd.DataFrame(j["dataframe_split"]["data"], columns=j["dataframe_split"]["columns"])
    df["montant"] = df["montant"].astype(float)
    for c in ["anciennete","freq_24h","nuit"]: df[c] = df[c].astype(int)
    pred = model.predict(df)
    if isinstance(pred, pd.DataFrame):
        pred = pred.iloc[:, 0]
    return jsonify({"predictions": pred.tolist()})
@app.route("/health")
def h(): return "ok"
app.run(host="127.0.0.1", port=1234)
