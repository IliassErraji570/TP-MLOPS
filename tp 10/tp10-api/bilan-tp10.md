# TP 10 - Bilan
Machine : Windows 11, Python 3.12.3, fastapi 0.165.2, uvicorn 0.56.0, scikit-learn 1.9.1.
Ecart : les ports 8000 et 8001 etaient pris par des conteneurs du TP 9 ; l'API a tourne
sur 8100 (au lieu de 8000) et le brouillon / la version lente sur 8101 (au lieu de 8001).
Mesures de charge faites sur 127.0.0.1 (sous Windows, "localhost" essaie d'abord ::1).
Fil rouge : Mme Benali -> probabilite 0.8899 partout (Flask, FastAPI, API v1, HTTPS, conteneur).

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane  | p95      |
|---------------------------------|-------|----------|----------|
| Modele charge une seule fois    | 33    | 29.1 ms  | 46.5 ms  |
| Modele recharge a chaque appel  | 10    | 95.0 ms  | 112.0 ms |
| 1 processus, 20 clients         | 36    | 541.3 ms | 621.8 ms |
| 2 processus, 20 clients         | 63    | 319.9 ms | 488.2 ms |

Rapport des medianes etape 6 : 95.0 / 29.1 = 3.3 fois plus lent quand le modele est recharge.
Etape 7 : 2 processus = 1.75 fois plus de debit, mediane divisee par 1.7.

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                                   | Version securisee                              |
|----------------------|--------------------|---------------------------------------------|------------------------------------------------|
| 1 HTTPS              | espion             | cle `admin` et dossier client lus en clair  | octets chiffres (16 03 01 ..., 17 03 03 ...)   |
| 2 Cle d'API          | dictionnaire       | cle trouvee en 11 essais (`admin`)          | 14 essais, 14 x 401 : echec                    |
| 3 Secrets            | docker history     | `ENV API_KEY=k3y-ex3mple-2026` + printenv   | aucune ligne, printenv vide (cle via --env-file) |
| 4 Validation         | entrees piegees    | 3 x 200 absurdes (montant -5000, nuit=7, role) + 3 x 500 | 6 x 422, modele jamais appele      |
| 5 Limite de debit    | 100 requetes       | 100 x 200 en 4.1 s                          | 54 x 200 + 46 x 429 (limite 60/min)            |
| 6 Erreurs discretes  | montant = abc      | 500, 5782 car. : chemin, ligne 18, libs     | 422, 151 car. ; brouillon corrige : 21 car.    |
| 7 Sans privileges    | touch dans models/ | `root`, modele_pirate.pkl cree              | `app`, Permission denied                       |
| 8 Journal            | lecture des logs   | 112 lignes avec `cle=admin` + donnees client | id, version, proba, duree ; 14 x 401, 7 x 422, 48 x 429 visibles, 0 donnee client |
