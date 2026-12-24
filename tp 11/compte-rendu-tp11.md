# TP 11 — Compte rendu : applications web et mobile pour le modèle

Parcours mobile choisi : **React Native (Expo)**, testé dans Chrome (taille iPhone, port 8081).
Projet : `tp11-projet/` (dépôt Git, commit `64e03c4`). Toutes les sorties citées sont dans `captures/`.
Fil rouge respecté : le dossier de Mme Benali donne **0,8899** avec l'API (uvicorn puis conteneur), Flask v1 et v2, Django et l'application mobile.
Résultats détaillés et tableaux remplis : `tp11-projet/bilan-tp11.md`.

## Écarts par rapport à l'énoncé

| Écart | Cause | Effet |
|---|---|---|
| Parcours React Native, pas Flutter | le SDK Flutter n'est pas installé sur le poste (`flutter: command not found`) | `app_fraude/` n'existe pas : `git add` signale `pathspec 'app_fraude' did not match`, sans gravité (prévu par l'énoncé) |
| Commandes en Git Bash / PowerShell sous Windows ; environnement `.venv` du TP 10 (`tp 10/.venv`) | poste Windows 11 | aucun ; `hostname -I` remplacé par `ipconfig` (adresse wifi 192.168.100.44) |
| Versions plus récentes : Django 6.1.4, Node.js 26.13.1, Expo SDK 58 | dernières versions disponibles | aucun |
| `pip install` (poste) avec `--use-feature=truststore` ; npm avec `NODE_OPTIONS=--use-system-ca` | l'analyse HTTPS d'Avast re-signe les certificats : `CERTIFICATE_VERIFY_FAILED` | aucun |
| Analyse HTTPS d'Avast désactivée pendant `docker build` (étape 15) | le `pip install` du conteneur échoue avec `CERTIFICATE_VERIFY_FAILED` (Avast intercepte aussi le trafic de Docker Desktop). Le cache du TP 10 ne sert pas : l'image `python:3.12-slim` a été mise à jour le 19/12 | Dockerfile inchangé, build réussi après désactivation (`captures/etape15_build.log`) |
| `createsuperuser --noinput` (compte `prof`, mot de passe donné par `DJANGO_SUPERUSER_PASSWORD`) | exécution sans terminal interactif | même compte que la commande interactive |
| Expo lancé en mode CI (`CI=1`) : pas de rechargement automatique | serveur lancé en arrière-plan | après chaque modification de `src/config.js` (tests 3 et 5), le serveur Expo a été redémarré |
| Test 8 (mode avion sur téléphone) non joué | pas de téléphone pendant la séance | même message que le test 4 (« Pas de connexion au service. ») : même cause, aucune connexion |
| Captures d'écran faites par Chrome piloté (Playwright) | automatisation | mêmes pages, mêmes saisies que dans l'énoncé (y compris `document.forms[0].noValidate = true` pour le test -5 côté serveur Django) |

## Réponses aux questions

**1. Flask v1 et montant -5.**
Le modèle ne proteste pas parce qu'il ne sait rien du sens des variables. Pour lui, `montant` est un nombre parmi d'autres : il applique ses calculs à -5 comme à 1 800 et renvoie une probabilité (0,0011, « Transaction normale »). Un montant négatif n'existe pas dans les données d'apprentissage, mais rien dans `predict_proba` ne le vérifie. La seule vérification de la version 1 est « est-ce un nombre ? ». On vérifie maintenant les données à quatre endroits, avant toute prédiction :
- **l'API** : bornes Pydantic (`Field(gt=0, le=1_000_000)`…) et `extra="forbid"`, réponse 422 ;
- **Flask v2** : dictionnaire `BORNES`, message « Valeur hors bornes : montant » ;
- **Django** : `forms.py` (`min_value=0.01`…), et le navigateur refuse déjà l'envoi grâce aux champs `number` (`min`/`max`) ;
- **l'application mobile** ne vérifie pas elle-même : elle s'appuie sur le 422 de l'API, que la couche service traduit en « Donnees saisies invalides. ».

**2. Flask (modèle dans le site) contre Django (appel de l'API) à la livraison d'un nouveau modèle.**
Avec Flask, chaque application qui embarque `model.pkl` doit recevoir la nouvelle copie et être redéployée (site, mobile, guichet…). Il faut aussi tenir les bornes à jour dans chaque application. On risque des versions différentes du modèle en production en même temps, sans savoir laquelle a répondu. Avec Django, seule l'API change. Le site et l'application mobile ne bougent pas, tant que le contrat (champs envoyés et renvoyés) est respecté. La version servie apparaît dans chaque réponse (`version_modele`) et dans le journal. L'historique Django enregistre aussi la référence `id_requete`. En contrepartie, chaque prédiction Django coûte un appel réseau, et le site dépend de la disponibilité de l'API : d'où le délai de 5 s et le message « Service de prediction indisponible ».

**3. Rôle des fichiers Django ; base du site contre journal de l'API.**
- `models.py` : la table `Verification` (une ligne par vérification : date, montant, ancienneté, freq_24h, nuit, probabilité, fraude, id_requete). `makemigrations`/`migrate` la créent dans `db.sqlite3`.
- `forms.py` : les champs et leurs bornes ; `is_valid()` refuse les valeurs hors bornes avant tout appel.
- `views.py` : la fonction `verifier`. Elle valide le formulaire, appelle l'API (clé dans `X-API-Key`, délai de 5 s), enregistre le résultat et rend le gabarit.
- `urls.py` : quelle adresse appelle quelle vue (`""` → `verifier`, `admin/` → administration), comme `@app.route` en Flask.
- `admin.py` : affiche l'historique dans l'administration (colonnes, filtre sur `fraude`).

La base du site garde les **données du dossier** (montant, ancienneté, opérations, nuit) avec le verdict et la date. Le journal de l'API ne garde que l'identifiant, la version, la probabilité et la durée, **sans aucune donnée personnelle**. Le site appartient à l'application métier : il a besoin de l'historique client, et c'est lui qui en a la responsabilité (accès protégé par l'administration). L'API est un service partagé. Son journal sert à l'exploitation (suivi, performance, incidents) et peut être lu par plus de monde : on y applique le principe de minimisation des données. La référence `id_requete` relie les deux sans copier les données.

**4. Pourquoi CORS pour 8081/8082 et pas pour Django ni pour le téléphone ; nouvelle page sur 8090.**
CORS est une règle **des navigateurs**. Une page chargée depuis `http://localhost:8081` qui appelle `http://localhost:8000` fait une requête vers une autre origine (le port est différent). Le navigateur envoie d'abord une pré-vérification `OPTIONS` et n'envoie le `POST` que si l'API répond `Access-Control-Allow-Origin` avec cette origine. Le test 6 le montre : « blocked by CORS policy » et `OPTIONS /v1/predict 400`. Django appelle l'API de **serveur à serveur** (bibliothèque `requests`) : aucun navigateur, donc aucune règle CORS (pas de ligne `OPTIONS` dans le journal). Sur un téléphone, l'application native fait ses appels HTTP directement, hors navigateur : pas de CORS non plus. Pour une page sur le port 8090 : ajouter `http://localhost:8090` à `ORIGINES_WEB` dans `api/.env`, puis **redémarrer l'API** (ou relancer le conteneur avec `--env-file`), car `.env` n'est lu qu'au démarrage. Vérifier ensuite avec `verifier_cors.py`. On corrige dans l'API, jamais dans l'application, et sans `"*"`.

**5. localhost dans l'émulateur, 10.0.2.2 dans Chrome, kIsWeb, vrai téléphone.**
Dans l'émulateur Android, `localhost` désigne **l'émulateur lui-même**, pas le poste : l'API n'y tourne pas. L'émulateur donne l'adresse spéciale `10.0.2.2` pour joindre le poste. Cette adresse n'existe que dans l'émulateur. Dans Chrome sur le poste, un appel à `10.0.2.2` ne joint personne : il attend jusqu'au délai puis échoue (« Le service ne repond pas »). `kIsWeb` vaut `true` quand l'application Flutter tourne dans un navigateur. `config.dart` choisit alors seul `http://localhost:8000`, et `http://10.0.2.2:8000` sinon (émulateur). Pour un vrai téléphone sur le même wifi, on met l'adresse IP du poste, ici `http://192.168.100.44:8000`. L'API doit écouter avec `--host 0.0.0.0` et le pare-feu Windows doit autoriser Python sur les réseaux privés.

**6. Tester la couche service avant l'écran ; cas 5 sans délai.**
La couche service est le seul endroit qui parle à l'API. La tester seule (`node essai.mjs`) vérifie les cinq situations du cours (200, 422, 401, connexion refusée, serveur muet) en quelques secondes, de façon reproductible et sans clics. Si quelque chose échoue, on sait que le problème vient de l'appel et pas de l'affichage. On obtient aussi les cinq messages que l'écran affichera. L'écran, écrit ensuite, n'a plus qu'à afficher un résultat ou un message. Sans délai d'attente au cas 5, le serveur muet accepte la connexion et ne répond jamais : `fetch` attendrait indéfiniment. L'écran resterait bloqué sur l'indicateur de chargement, le bouton désactivé, sans aucun message. L'utilisateur croirait l'application figée. Avec le délai, le message arrive après 8 s (mesuré : 8007 ms) et l'application reste utilisable.

**7. Les quatre états de l'écran ; bouton désactivé.**
1. **Saisie** : formulaire prêt, aucun résultat (`etape14_etat1_saisie.png`).
2. **Chargement** : `enCours = true`, indicateur à la place du texte, bouton grisé (`etape14_etat2_chargement.png`).
3. **Résultat** : verdict, probabilité, version du modèle et référence (`etape14_etat3_resultat.png`).
4. **Erreur** : message clair renvoyé par la couche service (`etape14_etat4_erreur.png`).

Le bouton est désactivé pendant l'appel pour éviter les **doubles envois**. Un utilisateur impatient qui tape plusieurs fois enverrait plusieurs requêtes : prédictions en double dans le journal, consommation de la limite de 60 requêtes par minute (risque de 429), et réponses qui arrivent dans le désordre et s'écrasent à l'écran. L'état grisé montre aussi que la demande est en cours.

**8. Passage d'uvicorn au conteneur sans toucher aux applications.**
C'est le **contrat** qui l'a rendu possible. Les applications ne connaissent que l'adresse (`http://localhost:8000`), la route `POST /v1/predict`, l'en-tête `X-API-Key` et le format JSON envoyé et renvoyé. Le conteneur publie le même port (`-p 8000:8000`), exécute le même code (`api.main:app`) avec le même modèle, et reçoit la même configuration par `--env-file .env` (clé et origines CORS). La façon de déployer l'API est un détail caché derrière ce contrat : Mme Benali obtient toujours 0,8899 (références 355d845d et 3465d021 dans `docker logs`).

**9. La clé cle-app-mobile-tp11 : quand reste-t-elle secrète ? application grand public ?**
Elle reste secrète tant qu'elle ne quitte pas le **serveur**. C'est le cas avec Django : elle est lue dans `api/.env`, utilisée de serveur à serveur, et le navigateur ne la voit jamais. Dans l'application mobile, elle est écrite dans `src/config.js`. Elle est donc livrée à chaque utilisateur et lisible par quiconque décompile l'APK ou ouvre les outils du navigateur (elle apparaît dans l'en-tête `X-API-Key`). Elle **identifie** l'application, elle n'**authentifie** personne. Pour une application grand public :
- authentifier les **utilisateurs** (compte et mot de passe, OAuth 2 / OpenID Connect) et délivrer des jetons de courte durée (JWT) propres à chacun, révocables ;
- ou faire passer l'application par un serveur intermédiaire (backend-for-frontend) qui garde la vraie clé, comme Django ;
- limiter le débit **par utilisateur**, surveiller les abus, et pouvoir changer la clé de l'application sans casser les anciennes versions ;
- éventuellement attester l'application (Play Integrity / App Attest).

**10. HTTP en clair refusé par Android : que changer avant publication ?**
Côté **API** : la servir en **HTTPS**, avec un nom de domaine et un certificat valide d'une autorité reconnue (Let's Encrypt, ou un hébergeur ou une passerelle qui termine TLS), comme la pratique 1 du TP 10. Mettre à jour `ORIGINES_WEB` avec les vraies adresses `https://` des pages web, et ne plus exposer le port HTTP.
Côté **application** : remplacer l'adresse de `config` par `https://api.mondomaine…` (jamais `localhost`, `10.0.2.2` ni une IP locale). **Retirer** `android:usesCleartextTraffic="true"` du manifeste, ajouté pour le TP. Garder la permission `INTERNET`, puis reconstruire l'APK ou l'AAB en mode release. Le trafic est alors chiffré : la clé et les données du client ne circulent plus en clair, ce que montrait l'espion de l'étape 9 du TP 10.

## Livrables

- `tp11-projet/` commité : `api/` (sans `.env`), `web_flask/`, `web_django/` (sans `db.sqlite3`), `app_mobile/` (sans `node_modules`), `muet.py`, `README.md`, `.gitignore`, `bilan-tp11.md`.
- `captures/` :
  - Flask : `etape04_flask_v1_*.png`, `etape05_flask_v2_*.png`.
  - Django : `etape09_django_*.png`, administration `etape09_django_admin.png`.
  - Écran mobile : quatre états `etape14_etat1..4_*.png`.
  - Trace : `etape16_trace.txt` et `etape16_*.png`.
  - Plan de tests : `etape17_*`.
  - Sorties texte de chaque étape : `etapeNN_*.txt`.
- Bonus APK : non réalisé (Android Studio absent).
