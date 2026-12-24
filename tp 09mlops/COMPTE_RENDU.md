# TP 9 — Conteneuriser un modèle avec Docker et le déployer sur Kubernetes

Compte rendu — réalisé le 2026-12-07 sous Windows 11 / PowerShell 5.1.
Toutes les valeurs ci-dessous proviennent des sorties réelles conservées dans `preuves/`.

## Environnement

| Outil | Version constatée |
|---|---|
| Docker Desktop | client et serveur 29.9.3 |
| kubectl | v1.36.1 (client Docker Desktop) ; v1.37.0 dans le conteneur utilisé (voir « Écarts ») |
| kind | v0.33.0 go1.26.7 windows/amd64 (installé via `winget install -e --id Kubernetes.kind`) |
| Nœud Kubernetes | kindest/node v1.37.0 |
| Python hôte / conteneur | 3.12.3 / 3.12.16 (`python:3.12-slim`) |
| Bibliothèques | fastapi 0.162.0, uvicorn 0.54.0, scikit-learn 1.9.1, pandas 3.1.0, joblib 1.6.0 |

Modèle : `fraude-api/models/model.pkl`, copie à l'identique du modèle du TP 8. Il n'a été ni réentraîné ni modifié.
SHA256 identique à l'original : `107C9318…054B`.

## Résultats par étape

| Étape | Résultat obtenu | Preuve |
|---|---|---|
| 1 Premiers conteneurs | Python 3.12.3 sur la machine, 3.12.16 dans le conteneur ; « Bonjour depuis un conteneur » ; `essai` Exited (0) puis supprimé | `etape01_premiers_conteneurs.txt` |
| 2 Projet | scikit-learn 1.9.1 ; prédiction locale hors Docker : 0.8899 | `etape02_projet.txt` |
| 3–5 Fichiers | `api/main.py`, `api/client.py`, `requirements.txt`, `Dockerfile`, `.dockerignore` écrits en ascii, conformes au sujet | `fraude-api/` |
| 6 Build 1.0 | **105.9 s** au total, dont 75.9 s pour `RUN pip install` ; image `872309d6d90b`, 691 MB (contenu 157 MB) | `etape06_build_1.0.txt` |
| 7 Test Docker | /health → ok 1.0 ; **/predict → fraude True, probabilité 0.8899** ; requête sans `nuit` → **422** ; /docs → HTTP 200 | `etape07_test_docker.txt` |
| 8 Observer | logs uvicorn (200 / 422) ; sklearn 1.9.1 dans le conteneur ; 0.14 % CPU, 140.1 MiB / 11.57 GiB ; stop puis rm | `etape08_observer_nettoyer.txt` |
| 9 Cache | bon ordre après modification : **2.0 s** (pip CACHED) ; mauvais ordre la 1re fois : 120.8 s ; mauvais ordre après modification : **107.0 s** (pip refait en 88.0 s) | `etape09_*.txt` |
| 10 save/load | .tar de **149.95 Mo** ; ID `872309d6d90b` identique avant et après `docker load` | `etape10_save_load.txt` |
| 11 Cluster | `tp-mlops` créé en 223.3 s ; nœud Ready v1.37.0 ; image `fraude-api:1.0` chargée (`crictl images`) | `etape11_cluster_kind.txt` |
| 12–13 Déploiement | Deployment et Service créés ; pods en `0/1 Running` puis `1/1` après 12 s ; événement « Readiness probe failed… connection refused » au démarrage | `etape13_deploiement.txt` |
| 14 Appel cluster | via port-forward : **probabilité 0.8899**, `hote` = `fraude-api-7b597b698c-59jvm` | `etape14_appel_kubernetes.txt` |
| 15 Répartition | 139 réponses sur 2 pods (74 / 65), 0 erreur | `etape15_repartition.txt` |
| 16 4 pods | 4 pods prêts en 13 s ; 82 réponses réparties 19 / 18 / 23 / 22, 0 erreur | `etape16_scale_4.txt` |
| 17 Auto-réparation | pod `…qr6br` supprimé → `…vnzng` recréé automatiquement (0/1 à 8 s, 1/1 à 19 s) ; retour à 2 pods | `etape17_auto_reparation.txt` |
| 18 Rolling update | 1.0 → 2.0 : **510 requêtes, 0 erreur** ; v1.0 et v2.0 mélangées de 20:21:16 à 20:21:27 (≈ 12 s) ; révisions 1 et 2 | `etape18_*.txt` |
| 19 Panne et rollback | pod 2.1 en `Error`, 2 redémarrages, `FileNotFoundError: … 'models/modele.pkl'` ; client : **667 requêtes, 0 erreur**, uniquement v2.0 ; `rollout undo` → image `fraude-api:2.0`, révisions 1, 3, 4 | `etape19_*.txt` |
| 20 Nettoyage | Deployment et Service supprimés ; cluster supprimé ; images 2.0 et 2.1 supprimées ; .tar supprimé ; `fraude-api:1.0` conservée et revérifiée (0.8899) | `etape20_nettoyage.txt`, `verification_finale_image_1.0.txt` |

## Écarts par rapport au sujet (et justification)

1. **Interception TLS par Avast : `kubectl` exécuté dans un conteneur.**
   - Symptôme : depuis Windows, `kubectl get nodes` échouait avec `x509: certificate signed by unknown authority`.
   - Cause : Avast Web Shield intercepte le TLS de tous les processus Windows, `curl.exe` compris. Sur `127.0.0.1:63526`, il présentait un certificat émis par `Avast Web/Mail Shield Untrusted Root` au lieu de la CA `CN=kubernetes` du cluster.
   - Pourquoi la configuration d'Avast n'a pas été modifiée : la session n'a pas les droits administrateur et Avast n'offre pas de CLI ; changer sa configuration demande une action dans son interface. Faire confiance au certificat d'Avast ne suffirait pas non plus, car l'interception casse aussi l'authentification par certificat client de kubectl.
   - Solution retenue : `kubectl` (v1.37.0, image `kindest/node`) tourne dans un conteneur Linux branché sur le réseau Docker `kind`, avec le kubeconfig interne (`https://tp-mlops-control-plane:6443`).
   - Garanties : la vérification TLS reste complète (CA du cluster et certificat client), aucun `--insecure-skip-tls-verify` n'a été utilisé et Avast n'a pas été modifié.
   - Conséquence pour l'étape 14 : le « terminal 1 » est le conteneur `tp09-portforward`, qui exécute `kubectl port-forward --address 0.0.0.0` et publie le port sur `127.0.0.1:8081`.
2. **Ports.** Les ports 8000 et 8080 sont occupés par les conteneurs du projet churn (`churn_api`, `customer-churn-ai-api-1`). On a donc utilisé 8001 pour l'étape 7 et 8081 pour l'étape 14. Les conteneurs churn n'ont pas été touchés.
3. **pip sur l'hôte.** La même interception Avast faisait échouer pip (`CERTIFICATE_VERIFY_FAILED`). On a utilisé `pip install --use-feature=truststore`, qui valide les certificats avec le magasin Windows : la vérification est conservée. Les builds Docker, eux, n'étaient pas concernés.
4. **Durées de build.** Sans terminal interactif, BuildKit n'affiche pas la ligne « [+] Building X s ». Les durées totales ont donc été mesurées avec `Measure-Command`, et les durées de chaque instruction viennent du log `--progress=plain`.
5. **Valeurs différentes de l'énoncé, attendues car elles dépendent de la machine :**
   - durées plus longues (connexion et antivirus) ;
   - image de 691 MB au lieu de 918 MB, et .tar de 150 Mo au lieu de 219 Mo ;
   - adresses IP en 10.96.x et 10.244.x au lieu de 10.43.x ;
   - pas de message « Unable to find image », car `python:3.12-slim` était déjà présente ;
   - `docker ps` n'est pas vide, à cause des conteneurs churn ;
   - pas de phase `ContainerCreating` visible à l'étape 13 ;
   - à l'étape 19, le pod est capturé dans l'état `Error` : c'est l'état entre deux redémarrages, qui alterne avec `CrashLoopBackOff`.
6. **Fins de ligne de `api/main.py`.** Après les remplacements faits par `Get-Content`/`Set-Content` (étapes 9, 18 et 19), le fichier est en CRLF. Son contenu est identique ligne à ligne au code de l'étape 3, avec `VERSION = "1.0"` et `models/model.pkl`.
7. **Captures.** Les « captures » sont les sorties texte des commandes, enregistrées dans `preuves/`. La page /docs a été vérifiée par une requête HTTP (code 200, chemins `/health` et `/predict`) et non par un clic dans un navigateur.
8. **Expérience facultative de la question 7** (retrait de `preStop`) : **non réalisée**.

## Réponses aux questions

**1. Image et conteneur.**
- Une image est un modèle figé, en lecture seule : un système de fichiers en couches, plus une commande de démarrage. Exemple : `python:3.12-slim`.
- Un conteneur est une instance en cours d'exécution de cette image, avec sa propre couche inscriptible et son propre état.
- À l'étape 1, la même image a servi à lancer trois conteneurs successifs. `essai`, lancé sans `--rm`, restait visible dans `docker ps -a` (Exited (0)) jusqu'à `docker rm essai`, alors que l'image restait dans `docker images`.
- Après une modification de `api/main.py`, le code est figé dans l'image par `COPY api/`. Il faut donc reconstruire l'image (`docker build -t fraude-api:x .`), arrêter et supprimer l'ancien conteneur, puis en lancer un nouveau à partir de la nouvelle image. Sous Kubernetes, il faut en plus charger l'image (`kind load`) puis mettre à jour le Deployment (`kubectl set image`).

**2. Pourquoi `==` dans `requirements.txt`.**
- `==` fige la version exacte : chaque build installe les mêmes bibliothèques, ce qui rend l'environnement reproductible.
- Le modèle est un objet scikit-learn sérialisé avec joblib (pickle) sous la version 1.9.1.
- Sans version, pip installerait la dernière version de scikit-learn. Le chargement pourrait alors échouer (structures internes modifiées), émettre un `InconsistentVersionWarning`, ou surtout donner silencieusement une autre probabilité que 0.8899.
- Avec 1.9.1 figée, on retrouve bien 0.8899 dans les trois environnements.

**3. Durées de reconstruction de l'étape 9.**
- Bon ordre, après modification du code : **2.0 s**.
- Mauvais ordre, après modification du code : **107.0 s**, dont 88.0 s pour `pip install`. La première construction en mauvais ordre a pris 120.8 s.
- Explication : chaque instruction du Dockerfile produit une couche, et Docker réutilise une couche en cache tant que l'instruction et ses fichiers d'entrée n'ont pas changé. Dès qu'une couche est invalidée, toutes les couches suivantes sont reconstruites.
- Bon ordre : `requirements.txt` est copié et installé avant le code. La modification de `main.py` n'invalide que `COPY api/` et les couches suivantes, et `RUN pip install` reste `CACHED`.
- Mauvais ordre : `COPY . .` inclut `main.py`, donc toute modification invalide cette couche et oblige à réinstaller toutes les bibliothèques.

**4. `RUN` et `CMD`, `--host 0.0.0.0`, `EXPOSE`.**
- `RUN` s'exécute pendant la construction et son résultat est enregistré dans une couche de l'image (ici, l'installation des bibliothèques).
- `CMD` est la commande lancée au démarrage de chaque conteneur (ici, uvicorn). Elle ne s'exécute pas pendant le build.
- `--host 0.0.0.0` fait écouter uvicorn sur toutes les interfaces du conteneur. Avec 127.0.0.1, il n'accepterait que les connexions venant du conteneur lui-même, et ni la redirection de port de Docker ni le Service Kubernetes ne pourraient l'atteindre.
- `EXPOSE 8000` ne suffit pas : c'est seulement de la documentation ou des métadonnées. Pour joindre le service depuis la machine, il faut publier le port avec `-p` (ici `-p 8001:8000`, car 8000 était déjà pris), ou utiliser un Service avec port-forward dans Kubernetes.

**5. Deployment, Service et étiquette `app: fraude-api`.**
- Le Deployment décrit l'état souhaité : 2 pods à partir de l'image `fraude-api:1.0`. Il le maintient en recréant les pods manquants (étape 17), en changeant leur nombre (étape 16) et en gérant les mises à jour et les retours arrière (étapes 18 et 19).
- Le Service fournit une adresse et un nom DNS stables (`http://fraude-api`, ClusterIP 10.96.41.53, port 80 → 8000) et répartit les requêtes entre les pods prêts.
- L'étiquette `app: fraude-api` fait le lien : le `selector` du Deployment désigne les pods qu'il gère, et le `selector` du Service désigne les pods qui reçoivent le trafic.
- Si le Service sélectionnait `app: fraude`, il ne trouverait aucun pod : aucun endpoint. Les appels à `http://fraude-api` échoueraient (connexion refusée ou délai dépassé), et le client compterait 100 % d'erreurs alors que les pods tournent normalement.

**6. Passage de `0/1` à `1/1`, et rôle de la readinessProbe.**
- Un pod est `Running` dès que le conteneur démarre, mais il n'est compté comme prêt (`1/1`) que lorsque la sonde `GET /health` répond 200.
- Pendant le démarrage d'uvicorn et le chargement du modèle, les premières sondes échouent : « Readiness probe failed … connection refused » à l'étape 13. Les pods sont passés à `1/1` au bout de 12 s.
- Sans readinessProbe, le pod 2.1 aurait été considéré comme prêt dès le lancement de son processus. Il aurait été ajouté au Service et le rolling update aurait continué à remplacer les pods 2.0.
- Une partie des requêtes, puis toutes, auraient alors été envoyées vers un pod qui plante au démarrage (`FileNotFoundError`) : les clients auraient vu des erreurs de connexion.
- Avec la sonde, le client a compté 667 requêtes, 0 erreur, uniquement v2.0, et le déploiement est resté bloqué sans dommage jusqu'au `rollout undo`.

**7. Erreurs pendant la mise à jour de l'étape 18, et rôle de `preStop`.**
- Le client a compté **0 erreur sur 510 requêtes** pendant le passage de 1.0 à 2.0.
- `preStop: sleep 5` retarde de 5 s l'arrêt du conteneur. Pendant ce temps, Kubernetes retire le pod des endpoints du Service, et le pod finit les requêtes déjà en cours.
- Sans cette pause, le pod pourrait recevoir l'ordre d'arrêt (SIGTERM) alors que des requêtes lui sont encore acheminées. Le sujet indique 7 erreurs sur 533 requêtes sans `preStop`.
- Cette comparaison facultative n'a pas été refaite ici.

**8. Tableau avantage / mesure obtenue.**

| Avantage | Mesure obtenue |
|---|---|
| Cohérence | Probabilité **0.8899** pour Mme Benali à l'identique : en local dans le `.venv` (étape 2), dans Docker (étape 7, et revérifiée après le nettoyage) et dans Kubernetes via le Service (étape 14) ; scikit-learn 1.9.1 partout |
| Portabilité | Image exportée en un fichier .tar de **149.95 Mo**, supprimée puis rechargée avec le même ID **`872309d6d90b`** (étape 10) ; la même image a été transmise au cluster par `kind load` et a tourné sans modification |
| Évolutivité | 2 pods : 139 réponses (74 / 65), 0 erreur (étape 15) ; 4 pods prêts en 13 s : 82 réponses (19 / 18 / 23 / 22), 0 erreur (étape 16) ; pod supprimé recréé automatiquement en 19 s (étape 17) |
| Rapidité de reconstruction | 2.0 s avec le bon ordre, contre 107.0 s avec le mauvais (étape 9) |
| Mise à jour sans coupure | 1.0 → 2.0 : 510 requêtes, 0 erreur (étape 18) |
| Résilience / retour arrière | version 2.1 en panne : 667 requêtes, 0 erreur ; `rollout undo` vers la 2.0 (étape 19) |

## Livrables

- `fraude-api/` : `api/main.py`, `api/client.py`, `requirements.txt`, `Dockerfile`, `.dockerignore`, `k8s/deployment.yaml`, `k8s/service.yaml`, ainsi que `models/model.pkl`, conservé localement mais exclu de Git.
- `preuves/` : les sorties réelles de chaque étape, dont les sorties du client des étapes 15 à 19.
- Image `fraude-api:1.0` conservée pour les TP 10 et 12.

## Reproduire les tests

```powershell
cd "C:\Users\DELL\OneDrive\Desktop\tp mlflow\tp 09mlops\fraude-api"
docker build -t fraude-api:1.0 .
docker run -d --name fraude -p 8001:8000 fraude-api:1.0
Invoke-RestMethod -Method Post -Uri http://localhost:8001/predict -ContentType "application/json" `
    -Body '{"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}'
docker rm -f fraude

# Partie B (kubectl dans un conteneur sur le reseau kind, a cause d'Avast)
kind create cluster --name tp-mlops
kind load docker-image fraude-api:1.0 --name tp-mlops
kind get kubeconfig --internal --name tp-mlops | Set-Content -Encoding ascii $env:TEMP\kind-internal.config
function kubectl { docker run --rm -i --network kind -v "${env:TEMP}\kind-internal.config:/kube/config:ro" `
    -v "${PWD}:/work" -w /work --entrypoint kubectl kindest/node:v1.37.0 --kubeconfig /kube/config @args }
kubectl apply -f k8s/
kubectl run client --rm -i --restart=Never --image=fraude-api:1.0 '--' python api/client.py 10
kubectl delete -f k8s/; kind delete cluster --name tp-mlops; Remove-Item $env:TEMP\kind-internal.config
```
