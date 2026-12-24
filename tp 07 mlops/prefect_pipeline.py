# TP7 - Orchestration avec Prefect
# Dossier : tp 07 mlops
# Base : preparer.py -> entrainer.py -> evaluer.py -> validation gate (seuil_f1)
import json
import subprocess
import sys
import yaml
from prefect import flow, task

@task(name="1-preparation")
def preparation():
    print("=== 1 - Preparation ===")
    subprocess.run([sys.executable, "src/preparer.py"], check=True)
    return "data/prepare/train.csv"

@task(name="2-entrainement")
def entrainement(train_path):
    print("=== 2 - Entrainement ===")
    subprocess.run([sys.executable, "src/entrainer.py"], check=True)
    return "models/model.pkl"

@task(name="3-evaluation")
def evaluation(model_path):
    print("=== 3 - Evaluation ===")
    subprocess.run([sys.executable, "src/evaluer.py"], check=True)
    metrics = json.load(open("reports/metrics.json"))
    print("Metrics :", metrics)
    return metrics

@task(name="4-validation-gate")
def validation(metrics):
    print("=== 4 - Validation Gate ===")
    params = yaml.safe_load(open("params.yaml"))
    seuil = params["validation"]["seuil_f1"]
    f1 = metrics["f1"]
    print(f"F1 = {f1} / Seuil = {seuil}")
    if f1 < seuil:
        raise ValueError(f"ECHEC : F1 {f1} < seuil {seuil} -> modele NON valide, arret du pipeline")
    print(f"SUCCES : F1 {f1} >= {seuil} -> modele valide, pret pour deploiement")
    return True

@flow(name="pipeline-fraude")
def pipeline_fraude():
    train_path = preparation()
    model_path = entrainement(train_path)
    metrics = evaluation(model_path)
    validation(metrics)
    print("PIPELINE TERMINE AVEC SUCCES")

if __name__ == "__main__":
    pipeline_fraude()