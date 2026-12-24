# TP 11 - Projet fraude : modele + API REST + applications web et mobile

## API (dossier api/, port 8000)
    cd api
    uvicorn api.main:app --host 0.0.0.0 --port 8000 --env-file .env
ou dans un conteneur :
    docker build -t fraude-api:tp11 api
    docker run -d --name fraude-tp11 -p 8000:8000 --env-file api/.env fraude-api:tp11
Le fichier api/.env (non commite) contient API_KEY et ORIGINES_WEB : les pages web
autorisees a appeler l'API, separees par des virgules (8081 Expo, 8082 Flutter web).
Apres toute modification de .env : redemarrer l'API. Verification : python verifier_cors.py

Exemple de api/.env :
    API_KEY=cle-app-mobile-tp11
    ORIGINES_WEB=http://localhost:8081,http://localhost:8082

## Applications web (depuis ce dossier)
    Flask  (modele dans le site) : flask --app web_flask/app run --port 5000
    Django (appelle l'API)       : cd web_django ; python manage.py migrate
                                   python manage.py runserver 8080
    Historique Django            : http://localhost:8080/admin/ (python manage.py createsuperuser)

## Application mobile
Parcours choisi : React Native (Expo) : app_mobile/
Adresse et cle de l'API : src/config.js
    React Native : cd app_mobile ; npm install ; npm run web   (port 8081, ou npx expo start + Expo Go)
    Essai de la couche service sans ecran : cd app_mobile ; node --no-warnings essai.mjs
    (le cas 5 a besoin du serveur muet : python muet.py, port 8998)

## Contrat
POST /v1/predict, en-tete X-API-Key
envoi   : {montant, anciennete, freq_24h, nuit}
reponse : {fraude, probabilite, version_modele, id_requete}
Test : Mme Benali (1800, 30, 4, 1) -> probabilite 0.8899

## Ports
8000 API   5000 Flask   8080 Django   8081 Expo web   8082 Flutter web   8998 serveur muet

## Environnement teste
Windows 11, Python 3.12.3, fastapi 0.165.2, uvicorn 0.56.0, scikit-learn 1.9.1, Flask 3.1.3,
Django 6.1.4, Node.js 26.13.1, Expo SDK 58, Docker 29.9.3.
Sous Windows, si un antivirus analyse le HTTPS (Avast) : docker build echoue sur pip
(CERTIFICATE_VERIFY_FAILED) ; desactiver l'analyse HTTPS le temps du build.
