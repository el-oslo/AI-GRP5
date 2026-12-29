# HousePredict MLOps — Passation à l'agent

**Statut :** spécification proposée, système non encore implémenté.

## Mission

Développer un estimateur de prix immobiliers à vocation éducative, accessible au public, et démontrer un cycle de vie MLOps complet, reproductible de bout en bout.

L'exemple fourni par le professeur identifie les technologies suivantes : DVC, scikit-learn, MLflow, FastAPI, GitHub, Docker, le déploiement et Evidently.

GitHub Actions, Streamlit, GHCR et VPS/Caddy sont proposés comme choix d'implémentation. AWS ECS constitue une alternative si son utilisation est imposée.

## Ordre de lecture

1. `AGENTS.md` — Instructions d'implémentation et points de décision.
2. `01-project-specification.md` — Périmètre du projet et critères d'acceptation fonctionnels.
3. `02-learning-objectives.md` — Objectifs pédagogiques.
4. `03-technical-requirements.md` — Architecture, contrats et exigences opérationnelles.
5. `04-implementation-milestones.md` — Séquence d'exécution et définition des critères de réalisation.

## Paramètres par défaut nécessitant une confirmation

- Démonstration éducative publique, sans comptes utilisateurs ni prétentions de valorisation commerciale.
- Utilisation du jeu de données Ames Housing, avec des prix historiques en dollars américains. La version exacte de la source et son schéma doivent être vérifiés avant de commencer le développement.
- Python 3.11, entraînement sur CPU, trois modèles obligatoires et un quatrième modèle facultatif.
- Déploiement sur un VPS avec Docker Compose et Caddy. Les identifiants d'hébergement, le nom de domaine, le dépôt distant DVC et le budget ne sont pas fournis. Aucun service ne doit être acheté ni aucune publication externe effectuée sans autorisation.
- Calendrier indicatif de quatre semaines. Aucune date limite de rendu précise n'a été communiquée.

Aucun code, jeu de données, modèle entraîné, compte d'hébergement ou service opérationnel n'est inclus dans cette passation.

## Configuration locale du projet sous Windows

Utiliser Python 3.11 et exécuter les commandes depuis la racine du dépôt.

Docker est utilisé pour le test de vérification rapide (smoke test) M5 dans GitHub Actions ainsi que pour le déploiement.

L'instantané actuel des dépendances couvre l'environnement Windows pour le traitement des données et l'exécution des tests.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Pour l'environnement Python 3.11 local au workspace, créé lors de l'initialisation, le chemin de l'interpréteur est :

`.\.venv\py311\Scripts\python.exe`

Consulter [la provenance du jeu de données et ses conditions d'utilisation](docs/dataset-source.md).

## Préparer les données et exécuter les tests

```powershell
$python = '.\.venv\Scripts\python.exe' # Utiliser .venv\py311\Scripts\python.exe pour l'environnement créé lors de l'initialisation.
& $python -m src.housepredict.data acquire
& $python -m src.housepredict.data prepare
& $python -m pytest -q
```

La commande d'acquisition récupère le fichier journal original et vérifie son empreinte SHA-256.

Le fichier de référence DVC enregistre le même fichier pour le versionnement local. Un clone propre du dépôt peut récupérer directement ce fichier depuis le journal original.

Un dépôt DVC distant partagé reste à mettre en place.

La préparation génère les fichiers `development.csv`, `test.csv` et `split.json` dans le répertoire `data/processed`.

Après la préparation, ouvrir [le notebook d'analyse exploratoire des données (EDA)](notebooks/01-ames-eda.ipynb) avec le noyau Python 3.11.

Utiliser la partition de développement pour l'exploration des données et le réglage des modèles. Conserver la partition de test pour l'évaluation finale du modèle.

## Reproduire la comparaison des modèles en développement et consulter MLflow

Utiliser un environnement Python 3.11 activé afin que DVC puisse résoudre le même exécutable `python` pour chaque étape.

Sous Windows, il est également possible d'ajouter le dossier `Scripts` de l'environnement au début de la variable `PATH`.

```powershell
python -m pip install -r requirements-tracking.txt
python -m src.housepredict.data acquire
dvc repro
dvc dag
```

La commande `dvc repro` prépare la source de données verrouillée et génère la comparaison des modèles sur cinq folds dans :

`artifacts/dvc/development-cv.json`

L'évaluation sur le jeu de test indépendant est une commande distincte et explicite, documentée dans le [protocole de sélection des modèles](docs/model-selection.md).

Consulter également les [résultats enregistrés de M2](docs/m2-model-comparison.md).

Avec l'artefact M2 local vérifié et son manifeste situés dans `artifacts/m2`, importer l'évaluation terminée et ouvrir l'interface de suivi accessible uniquement en local :

```powershell
python -m src.housepredict.tracking
mlflow server --backend-store-uri sqlite:///artifacts/mlflow.db --host 127.0.0.1 --port 5000
```

Ouvrir `http://127.0.0.1:5000` et sélectionner **HousePredict**.

Comparer les exécutions selon la RMSE de validation croisée (CV RMSE).

La version approuvée pour la mise en production devra disposer d'une version enregistrée dans le registre des modèles, liée à l'empreinte vérifiée du modèle.

L'approbation du registre est en attente. L'accès distant au jeu de données dépend également de l'autorisation de stockage et du respect des conditions de la source.

## Exécuter la démonstration locale de prédiction

Depuis la racine du dépôt, utiliser l'environnement Python 3.11 dans deux terminaux.

Installer les dépendances de l'application une seule fois.

**Terminal 1 — Démarrer l'API :**

```powershell
python -m pip install -r requirements-app.txt
$env:HOUSEPREDICT_MODEL_SHA256 = '3e1f1d4de9841f2e15c6179d89f68ada19bccc1dbaca524abd41d7345654a1b8'
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

L'empreinte fournie en exemple provient de l'exécution M2 vérifiée.

L'API attend le modèle candidat local et son manifeste dans `artifacts/m2`.

Si ton artefact autorisé est stocké ailleurs, définir les chemins à l'aide des variables présentes dans `.env.example`.

Utiliser l'empreinte provenant de l'enregistrement de l'exécution de confiance.

**Terminal 2 — Démarrer l'interface Streamlit :**

```powershell
python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8080
```

Ouvrir `http://127.0.0.1:8080` et soumettre le formulaire.

La configuration Streamlit du projet désactive les statistiques d'utilisation et utilise par défaut une adresse locale (loopback).

Choisir un autre port uniquement si le port 8080 est déjà utilisé.

L'API accepte une superficie exprimée en pieds carrés, utilise le pipeline de prétraitement ajusté et renvoie un prix en dollars américains historiques.

Le modèle candidat est destiné aux travaux pratiques locaux.

L'endpoint de métriques approuvé renvoie le code HTTP 503 tant que la mise en production reste en attente.

```powershell
$request = @{
  GrLivArea = 1600; OverallQual = 7; YearBuilt = 2005; BedroomAbvGr = 3
  FullBath = 2; GarageCars = 2; Neighborhood = 'NAmes'; LotArea = 8500; TotalBsmtSF = 900
}
Invoke-RestMethod http://127.0.0.1:8000/ready
Invoke-RestMethod http://127.0.0.1:8000/api/v1/predict -Method Post -ContentType 'application/json' -Body ($request | ConvertTo-Json)
python -m pytest -q
```

Consulter le [guide opérationnel de livraison et de retour arrière](docs/deployment.md) pour le contrôle du conteneur via GitHub Actions et la procédure de mise en production autorisée sur le VPS.

## Référence de l’API

Le service FastAPI de `backend/app.py` écoute sur `http://127.0.0.1:8000` dans la démo locale. Il n’a aucune authentification. Dans le déploiement VPS, Caddy renvoie 404 pour `/api`, `/api/*`, `/health`, `/ready`, `/docs`, `/redoc` et `/openapi.json` ; seul le frontend Streamlit est public, et il appelle l’API par le réseau interne.

| Méthode | Chemin | Rôle | Codes de statut |
| --- | --- | --- | --- |
| GET | `/health` | Vérifier que le processus fonctionne | 200 |
| GET | `/ready` | Vérifier qu’un modèle validé est chargé | 200, 503 |
| POST | `/api/v1/predict` | Estimer un prix de vente | 200, 422, 500, 503 |
| GET | `/api/v1/model/info` | Décrire le modèle et ses entrées | 200, 503 |
| GET | `/api/v1/model/metrics` | Renvoyer les métriques d’évaluation du modèle approuvé | 200, 503 |
| GET | `/docs` | Swagger UI (généré par FastAPI) | 200 |
| GET | `/redoc` | ReDoc (généré par FastAPI) | 200 |
| GET | `/openapi.json` | Schéma OpenAPI (généré par FastAPI) | 200 |

Les pages `/docs` et `/redoc` chargent leurs scripts depuis un CDN public : le navigateur a donc besoin d’un accès à Internet.

### GET /health

Renvoie toujours `{"status": "ok"}` tant que le service fonctionne, même si aucun modèle n’est chargé.

### GET /ready

Renvoie `{"status": "ready"}` lorsque le modèle est chargé. Sinon, renvoie 503 avec `{"detail": "Model unavailable"}`.

Le modèle est chargé une seule fois au démarrage. Il reste indisponible si `HOUSEPREDICT_MODEL_SHA256` n’est pas définie, si la vérification des fichiers échoue, ou si `HOUSEPREDICT_REQUIRE_APPROVED=1` et que le modèle n’est pas approuvé. Redémarrez le service après avoir corrigé la configuration.

### POST /api/v1/predict

Envoyez un objet JSON contenant les neuf champs. Les champs supplémentaires sont refusés. Le typage est strict : les nombres envoyés sous forme de chaînes, les booléens, `null`, l’infini et `NaN` sont refusés, et les champs entiers n’acceptent pas les décimaux comme `7.0`.

| Champ | Type | Valeurs acceptées | Description |
| --- | --- | --- | --- |
| `GrLivArea` | nombre | 334 à 5642 | Surface habitable hors sous-sol (pi²) |
| `OverallQual` | entier | 1 à 10 | Qualité générale |
| `YearBuilt` | entier | 1872 à 2010 | Année de construction |
| `BedroomAbvGr` | entier | 0 à 8 | Chambres hors sous-sol |
| `FullBath` | entier | 0 à 4 | Salles de bain complètes |
| `GarageCars` | entier | 0 à 5 | Capacité du garage (voitures) |
| `Neighborhood` | chaîne | Voir la liste ci-dessous | Quartier d’Ames |
| `LotArea` | nombre | 1300 à 215245 | Surface du terrain (pi²) |
| `TotalBsmtSF` | nombre | 0 à 6110 | Surface du sous-sol (pi²) |

Quartiers : `Blmngtn`, `Blueste`, `BrDale`, `BrkSide`, `ClearCr`, `CollgCr`, `Crawfor`, `Edwards`, `Gilbert`, `Greens`, `GrnHill`, `IDOTRR`, `Landmrk`, `MeadowV`, `Mitchel`, `NAmes`, `NPkVill`, `NWAmes`, `NoRidge`, `NridgHt`, `OldTown`, `SWISU`, `Sawyer`, `SawyerW`, `Somerst`, `StoneBr`, `Timber`, `Veenker`.

Requête (syntaxe Bash ; un exemple PowerShell figure plus haut, dans la section « Exécuter la démonstration locale de prédiction ») :

```bash
curl -X POST http://127.0.0.1:8000/api/v1/predict \
  -H 'Content-Type: application/json' \
  -d '{"GrLivArea":1600,"OverallQual":7,"YearBuilt":2005,"BedroomAbvGr":3,"FullBath":2,"GarageCars":2,"Neighborhood":"NAmes","LotArea":8500,"TotalBsmtSF":900}'
```

Réponse 200 (valeurs fictives) :

```json
{
  "prediction_usd": 200000.0,
  "currency": "USD",
  "model_version": "example-version",
  "request_id": "00000000-0000-0000-0000-000000000000"
}
```

Erreurs :

- 422 : corps invalide. `detail` est une liste d’objets avec `loc`, `msg` et `type` ; les valeurs envoyées ne sont pas renvoyées dans des champs distincts. La validation a lieu avant la vérification du modèle.
- 503 : `{"detail": "Model unavailable"}`.
- 500 : `{"detail": "Prediction failed"}`, par exemple lorsque le modèle produit un prix négatif ou non fini.

### GET /api/v1/model/info

Renvoie les champs suivants :

- `model_version`, `algorithm`, `approval_status` : issus du manifeste du modèle.
- `schema_version` : actuellement `"1"`.
- `scope` : les données couvertes par le modèle (Ames, Iowa, 2006–2010, dollars de l’époque).
- `inputs` : une entrée par champ, avec son titre, son type et ses limites (`enum` pour `Neighborhood`).

Renvoie 503 si aucun modèle n’est chargé.

### GET /api/v1/model/metrics

Renvoie `model_version`, `development_cv` et `held_out_test` depuis le manifeste. Renvoie 503 avec `Model unavailable` si aucun modèle n’est chargé, ou `Approved evaluation metrics unavailable` si `approval_status` ne vaut pas `approved`.
