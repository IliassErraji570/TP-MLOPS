# TP 10 — Compte rendu : construire, déployer et sécuriser l'API REST du modèle

Toutes les sorties citées sont dans `captures/` (une capture par étape). Fil rouge respecté :
le dossier de Mme Benali donne **0,8899** avec Flask, FastAPI, l'API v1, la version HTTPS et le conteneur.

## Écarts par rapport à l'énoncé

| Écart | Cause | Effet |
|---|---|---|
| API sur le port **8100** (au lieu de 8000), brouillon et version lente sur **8101** (au lieu de 8001) | les ports 8000 et 8001 étaient occupés par des conteneurs du TP 9 (`churn_api`, `fraude`) | aucun, seuls les numéros changent |
| Mesures de charge sur `127.0.0.1` | sous Windows, `localhost` tente d'abord `::1` (refusé) avant IPv4, ce qui fausse les latences | mesures fiables |
| Agents Avast désactivés pendant la partie C | l'analyse HTTPS d'Avast intercepte toutes les connexions TLS de `python.exe`, même locales, et re-signe le certificat avec « Avast Web/Mail Shield Untrusted Root » : `CERTIFICATE_VERIFY_FAILED` | aucun après désactivation (c'est d'ailleurs une démonstration réelle d'un « homme du milieu », comme l'espion de l'étape 9) |
| Versions installées plus récentes : fastapi 0.165.2, uvicorn 0.56.0, httpx2 2.18.1 | dernières versions disponibles | 422 s'affiche « Unprocessable Entity » au lieu de « Unprocessable Content » |

## Réponses aux questions

**1. Flask 500 contre FastAPI 422 pour `montant=abc`.**
FastAPI aide le développeur de l'application cliente. Le code 422 dit « l'erreur vient de ta requête », et le corps JSON indique précisément le champ fautif (`loc: ["body","montant"]`), le type d'erreur (`float_parsing`) et la valeur reçue (`"abc"`). Le développeur corrige sans contacter personne. Flask répond 500 avec une page HTML générique : le client croit que le serveur est en panne, ne sait pas quel champ corriger, et ne peut pas traiter la réponse automatiquement.

**2. 404, 405 et 422 (étape 4).**
- **404 Not Found** : l'adresse n'existe pas (`POST /predict` : la route est maintenant `/v1/predict`).
- **405 Method Not Allowed** : l'adresse existe mais pas avec cette méthode (`GET /v1/predict` alors que la route n'accepte que `POST`).
- **422 Unprocessable Entity** : la bonne adresse et la bonne méthode, mais le contenu viole le schéma (`montant=-5` < 0, champ `pays` interdit par `extra="forbid"`).
Les trois sont des erreurs du client (4xx), à des niveaux différents : adresse, puis méthode, puis données.

**3. Médianes de l'étape 6.**
Modèle chargé une fois : **29,1 ms** ; rechargé à chaque appel : **95,0 ms** ; rapport ≈ **3,3** (33 contre 10 req/s). Les cinq tests passent quand même avec `main_lent.py`, parce qu'ils ne vérifient que des *résultats fonctionnels* (codes HTTP, probabilité 0,8899, version) : la réponse est juste, seulement lente. Un **test de performance** (ou de charge) l'aurait détecté : par exemple une assertion sur la latence (« médiane < 50 ms sur 100 appels ») ou un test de non-régression de performance comparant à une référence, comme `tests/charge.py`.

**4. Débits de l'étape 7.**
1 processus : **36 req/s** (médiane 541 ms) ; 2 processus : **63 req/s** (médiane 320 ms). Avec `--workers 2`, la limite de 60 requêtes/minute **n'est plus respectée exactement** : le compteur `appels` est un dictionnaire en mémoire, propre à chaque processus. Chaque processus compte de son côté, et la répartition des requêtes entre les deux est imprévisible : une clé peut obtenir jusqu'à **120 requêtes par minute** (60 par processus). Pour une limite exacte, il faut un compteur partagé (Redis) ou une passerelle placée devant l'API.

**5. Clé de 43 caractères en HTTP.**
Non. L'espion lit l'en-tête `X-API-Key` en clair, quelle que soit la longueur de la clé : une clé longue et aléatoire résiste à la *devinette* (étape 10), pas à l'*écoute*. Il faut toujours combiner **une clé forte et HTTPS** : la clé authentifie le client, HTTPS empêche de la lire en route.

**6. Les 401 ne sont pas limités.**
`limiter_debit` dépend de `verifier_cle` : une clé fausse est rejetée (401) avant d'être comptée. Protections possibles :
- limiter aussi par **adresse IP** les échecs d'authentification (ex. 10 échecs par minute et par IP, puis 429 ou blocage temporaire), avec un délai croissant après chaque échec ;
- faire tenir cette limite par une **passerelle ou un pare-feu applicatif** (Nginx `limit_req`, API Gateway, fail2ban sur les 401 du journal) ;
- **alerter** sur un pic de 401 dans le journal (pratique 8).
Avec une clé de 43 caractères (≈ 256 bits), même des millions d'essais n'ont aucune chance : la limite protège surtout la disponibilité du service.

**7. `.env` dans `.gitignore` et `.dockerignore`.**
Ce sont deux canaux de fuite différents. `.gitignore` empêche la clé d'entrer dans le dépôt Git (et son historique, copié par chaque clone). `.dockerignore` empêche `COPY` de l'embarquer dans l'image, où `docker history` ou un simple `cat` la révéleraient à quiconque récupère l'image. En production, la clé vient d'un **coffre à secrets** (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, Secrets Kubernetes) et est injectée au lancement comme variable d'environnement, jamais écrite dans le code ni dans l'image.

**8. Probabilité pour `nuit = 7`.**
Une erreur 500 se voit : le client échoue, les journaux et la supervision l'enregistrent, quelqu'un enquête. Une réponse 200 avec une probabilité (ici 0,8899) est une **erreur silencieuse** : le modèle n'a jamais vu `nuit = 7` (variable binaire), sa sortie n'a aucun sens, mais elle est utilisée comme une vraie décision (bloquer ou laisser passer une transaction). Personne ne s'en aperçoit, et un attaquant peut exploiter ces entrées hors domaine pour obtenir la réponse qui l'arrange (montant négatif → probabilité 0,0011, donc « pas de fraude »).

**9. Code de l'API ou déploiement ?**

| Pratique | Assurée par |
|---|---|
| 2 Clé d'API (`APIKeyHeader`, `compare_digest`) | code |
| 4 Validation (schéma `Transaction`, bornes, `extra="forbid"`) | code |
| 6 Erreurs discrètes (pas de `debug=True`, 422 au lieu de traces) | code (et option de lancement) |
| 8 Journal sans donnée personnelle | code |
| 5 Limite de débit | code ici (`limiter_debit`) ; en production, plutôt le déploiement (passerelle, Redis) |
| 3 Secrets | les deux : le code lit `os.environ`, le déploiement fournit la clé (`--env-file`, coffre) et l'exclut de Git et de l'image |
| 1 HTTPS | déploiement (`--ssl-certfile` d'uvicorn ici, souvent Nginx ou une passerelle) |
| 7 Conteneur sans privilèges | déploiement (`USER app` dans le Dockerfile) |

## Mesures et tableau de sécurité

Voir `bilan-tp10.md`.
