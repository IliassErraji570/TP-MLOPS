# TP 11 - Bilan
Parcours mobile : React Native (Expo SDK 58)     Appareil : navigateur (Chrome, taille iPhone 390 x 844, port 8081)
Machine : Windows 11, Python 3.12.3, Flask 3.1.3, Django 6.1.4, Node.js 26.13.1, Docker 29.9.3.
Adresse du poste sur le wifi : 192.168.100.44 (`/health` y repond 200).
Fil rouge : Mme Benali -> 0.8899 partout (API uvicorn, Flask v1 et v2, Django, application, conteneur).

## Contrat (etape 3)
| Champ envoye | Type   | Bornes            |   | Champ renvoye  | Type   |
|--------------|--------|-------------------|---|----------------|--------|
| montant      | float  | > 0 et <= 1 000 000 (MAD) |   | fraude         | bool   |
| anciennete   | int    | 0 a 600 (mois)    |   | probabilite    | float (4 decimales) |
| freq_24h     | int    | 0 a 500           |   | version_modele | str ("1.0.0") |
| nuit         | int    | 0 ou 1            |   | id_requete     | str (8 caracteres hex) |

Champ inconnu refuse (`extra="forbid"`). En-tete obligatoire : `X-API-Key`.

| Code | Cas |
|------|-----|
| 200 | prediction renvoyee |
| 401 | cle absente ou invalide (`{"detail":"cle d'API absente ou invalide"}`) |
| 422 | donnees hors schema (ex. montant -5 : `greater_than`, `loc: ["body","montant"]`) |
| 429 | plus de 60 requetes par minute pour une cle |

Remarque : `/docs` ne documente que 200 et 422. Les codes 401 et 429 sont leves par les
dependances `verifier_cle` et `limiter_debit` ; ils sont reels (verifies avec `appel.py`)
mais ne figurent pas dans le schema OpenAPI.

## Flask et Django (etapes 4 a 9)
| Test                      | Flask v1 | Flask v2 | Django |
|---------------------------|----------|----------|--------|
| Mme Benali                | Fraude probable : probabilite 0.8899 | Fraude probable : probabilite 0.8899 | Fraude probable : probabilite 0,8899 - modele 1.0.0, reference 41b959e4 |
| montant = -5              | Transaction normale : probabilite 0.0011 (verdict absurde) | Valeur hors bornes : montant | navigateur : « Value must be greater than or equal to 0.01. » ; serveur : « Assurez-vous que cette valeur est superieure ou egale a 0.01. » |
| montant = abc             | Tous les champs doivent etre des nombres. | Tous les champs doivent etre des nombres. | (champ number : saisie impossible) |
| API arretee               | (sans objet)        | (sans objet) | Service de prediction indisponible, reessayez plus tard. |

Autres dossiers Django : (250, 84, 1, jour) -> Transaction normale, 0,0, ref. f70c538b ;
(12000, 2, 15, nuit) -> Fraude probable, 1,0, ref. f4d3f89f.
Administration : 3 lignes (41b959e4, f70c538b, f4d3f89f), chacune retrouvee dans le journal de l'API
(`prediction id=41b959e4 ... proba=0.8899`, `id=f70c538b ... proba=0.0000`, `id=f4d3f89f ... proba=1.0000`).
Le test -5 n'apparait ni dans l'historique ni dans le journal.

## Couche service sans ecran (etape 12)
| Cas | Message | Duree |
|-----|---------|-------|
| 1. Benali | fraude=true probabilite=0.8899 version=1.0.0 ref=577d3df7 | 282 ms |
| 2. montant -5 | Donnees saisies invalides. | 13 ms |
| 3. mauvaise cle | Application non autorisee. | 8 ms |
| 4. API arretee (port 8999) | Pas de connexion au service. | 5 ms |
| 5. API muette (3 s) | Le service ne repond pas, reessayez. | 3014 ms |

## Plan de tests (etape 17)
| # | Test                  | Message attendu                         | Obtenu | Capture |
|---|-----------------------|-----------------------------------------|--------|---------|
| 1 | Mme Benali            | verdict, 0.8899, version, reference     | Fraude probable, Probabilite : 0.8899, modele 1.0.0 - ref. e0e9879f | etape17_t1_benali.png |
| 2 | montant = -5          | Donnees saisies invalides.              | Donnees saisies invalides. (console : 422) | etape17_t2_moins5.png |
| 3 | mauvaise cle          | Application non autorisee.              | Application non autorisee. (console : 401) | etape17_t3_mauvaise_cle.png |
| 4 | conteneur arrete      | Pas de connexion / Service indisponible | application : Pas de connexion au service. (ERR_CONNECTION_REFUSED) ; Django : Service de prediction indisponible, reessayez plus tard. | etape17_t4_mobile_conteneur_arrete.png, etape17_t4_django_conteneur_arrete.png |
| 5 | API muette            | Le service ne repond pas, reessayez.    | bouton grise pendant l'appel, puis Le service ne repond pas, reessayez. (8007 ms) | etape17_t5_api_muette_chargement.png, etape17_t5_api_muette.png |
| 6 | sans CORS (web)       | Pas de connexion au service.            | Pas de connexion au service. ; console : « blocked by CORS policy: Response to preflight request doesn't pass access control check » ; journal : AUCUNE puis OPTIONS 400 | etape17_t6_sans_cors.png |
| 7 | Django, montant -5    | refuse, aucune ligne dans le journal    | Assurez-vous que cette valeur est superieure ou egale a 0.01. ; 9 lignes avant, 9 apres dans docker logs | etape17_t7_django_moins5.png |
| 8 | mode avion (tel.)     | Pas de connexion au service.            | non joue : pas de telephone pendant la seance (test 4 = meme message, meme cause : aucune connexion) | - |

## Trace (etape 16)
Reference application : 355d845d  Reference Django : 3465d021
Lignes du journal (`docker logs fraude-tp11`) :
    INFO prediction id=355d845d version=1.0.0 proba=0.8899 duree_ms=31.2
    INFO prediction id=3465d021 version=1.0.0 proba=0.8899 duree_ms=25.2
La requete de l'application est precedee de `OPTIONS /v1/predict 200` (pre-verification CORS) ;
celle de Django (appel de serveur a serveur) n'en a pas.
