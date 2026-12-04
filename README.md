# Forward to the Past

Projet collectif de formation Data Analyst (Wild Code School), consacré à l'étude du marché du cinéma et à la recommandation de films.

## 🎬 Présentation du projet

Forward to the Past s'inscrit dans le cadre d'un appel à projets fictif du CNC. Le projet associe la constitution d'un catalogue de films à une application de ciné-club permettant de découvrir des œuvres selon ses goûts.

Le projet s'articule autour de trois axes :

- La création et l'enrichissement d'un catalogue de films à partir de plusieurs sources de données cinématographiques.
- La construction d'un moteur de recommandation hybride, combinant les caractéristiques des films, les préférences et interactions des membres ainsi que le filtrage collaboratif.
- L'exploitation de ces données et des recommandations dans une application interactive Streamlit.

## 🏗️ Vue d'ensemble

```mermaid
flowchart TD
    A[Sources IMDb] --> D[Création et filtrage du catalogue]
    B[Source TMDB] --> D
    C[Entrées France] --> D
    D --> E[Enrichissement du catalogue]
    A --> E
    F[Suppléments de casting et de synopsis] --> E
    E --> G[Catalogue enrichi CSV]
    G --> H[Application Streamlit]
    I[(SQLite : membres et interactions)] <--> H
    H --> J[Recommandations de films]
```

Le pipeline est exécuté depuis `main.py`. Le catalogue enrichi constitue la source de référence de l'application. Les comptes, préférences, interactions et réglages du moteur sont conservés séparément dans une base SQLite.

Cette séparation permet de reconstruire le catalogue indépendamment des données enregistrées dans l'application. Les films sont identifiés par leur identifiant IMDb (`tconst`).

## ⚙️ Installation de l'environnement Python

Prérequis : Git, Python 3.12 (version utilisée lors de la recette initiale : 3.12.10), une connexion Internet pour télécharger les sources IMDb et afficher les affiches TMDB, ainsi que suffisamment d'espace disque pour les données et les exports.

### 1. Cloner le dépôt

```bash
git clone https://github.com/Nedakh-aka/forward-to-the-past
cd forward-to-the-past
```

### 2. Créer l'environnement virtuel

```bash
python -m venv .venv
```

### 3. Activer l'environnement

**Windows — Git Bash :**

```bash
source .venv/Scripts/activate
```

**Linux / macOS :**

```bash
source .venv/bin/activate
```

### 4. Installer les dépendances

```bash
python -m pip install -r requirements.txt
```

Le fichier `requirements.txt` rassemble les dépendances du pipeline de données et de l'application Streamlit.

### 5. Vérifier l'installation

```bash
python --version
python -m pip check
```

Le programme exécute les notebooks avec le kernel Jupyter `python3`. Celui-ci doit utiliser l'interpréteur de l'environnement virtuel `.venv`. Les dépendances nécessaires à l'exécution des notebooks doivent donc être installées dans cet environnement.

## 📂 Préparer les données

Avant la première exécution, placer le fichier TMDB fourni pour le projet dans `data/raw/`, en conservant son nom exact :

```text
data/raw/TMDB_movie_dataset_v11.csv
```

Vérifier également la présence des fichiers suivants dans `data/supplements/` :

| Fichier | Rôle |
|---|---|
| `Entrees_France.csv` | Données de fréquentation des films en France (obligatoire) |
| `film_description_enrichi.csv` | Descriptions françaises des films (obligatoire pour l'enrichissement) |
| `title.principals.csv` | Compléments manuels des acteurs et réalisateurs (facultatif) |

Le fichier TMDB est à récupérer auprès du groupe. Les suppléments doivent également être récupérés auprès du groupe s'ils ne sont pas présents dans le dépôt.

Les cinq archives IMDb suivantes sont automatiquement téléchargées dans `data/raw/` lorsqu'elles sont absentes :

- `name.basics.tsv.gz`
- `title.akas.tsv.gz`
- `title.basics.tsv.gz`
- `title.principals.tsv.gz`
- `title.ratings.tsv.gz`

Il n'est pas nécessaire de les télécharger ni de les décompresser manuellement. Les archives déjà présentes sont réutilisées par défaut. Les données IMDb sont actualisées régulièrement ; les résultats peuvent donc évoluer selon la date des sources utilisées.

## 🔄 Construire le catalogue

Depuis la racine du dépôt, avec l'environnement virtuel activé :

```bash
python main.py
```

Cette commande crée le catalogue filtré puis l'enrichit à partir des sources brutes. Aucun lancement manuel des notebooks n'est nécessaire.

### Options disponibles

| Commande | Comportement |
|---|---|
| `python main.py` | Réutilise les archives IMDb présentes, télécharge celles qui manquent et enrichit le catalogue depuis les sources brutes. |
| `python main.py -i` | Génère les six fichiers intermédiaires et les utilise pour l'enrichissement. Ces fichiers peuvent également servir à d'autres traitements. |
| `python main.py -f` | Force le téléchargement des cinq archives IMDb, même si elles sont déjà présentes. |
| `python main.py -if` | Combine le téléchargement forcé et la génération des fichiers intermédiaires. |

Les options longues sont `--interim` et `--forcer-telechargement`. Pour afficher l'aide :

```bash
python main.py --help
```

L'option `-f` concerne uniquement les archives IMDb ; elle ne télécharge pas le fichier TMDB ni les suppléments. Le mode `-i` régénère les intermédiaires à chaque exécution du programme.

Le terminal affiche la progression des traitements. La durée dépend de la machine, du mode choisi et du débit Internet. Lors de la recette initiale sous Windows, une exécution standard avec les archives locales a pris environ 7 minutes.

### Fichiers générés

- `data/processed/catalogue.csv` : catalogue filtré avant enrichissement (18 colonnes).
- `data/processed/catalogue_enrichi.csv` : catalogue final enrichi (24 colonnes), utilisé par l'application Streamlit.
- `data/interim/` : six sources réduites, générées uniquement avec l'option `-i` lors d'une exécution de `main.py`.

Les fichiers de sortie correspondants sont remplacés lors de leur régénération. Une exécution réussie se termine par le message `Construction du catalogue terminée` et affiche le chemin du catalogue final ainsi que le temps total.

Le catalogue est considéré comme immuable pendant l'exécution de l'application. Arrêter Streamlit avant de reconstruire ou de remplacer le catalogue, puis relancer l'application. Si les métadonnées indexées changent sans modification des identifiants IMDb, supprimer également les fichiers `app/static/recherche_*.json` avant le redémarrage afin de régénérer l'index de recherche.

## 🚀 Lancer l'application Streamlit

Une fois le catalogue enrichi disponible, depuis la racine du dépôt et avec l'environnement virtuel activé :

```bash
cd app
python -m streamlit run app.py
```

L'application est accessible à l'adresse [http://localhost:8501](http://localhost:8501). Pour l'arrêter, utiliser `Ctrl+C` dans le terminal.

Au premier lancement sur une base vide, l'application crée la base SQLite `app/data/fttp.db` et génère automatiquement les membres fictifs et leurs interactions. Il est ensuite possible de sélectionner un profil de démonstration directement depuis l'accueil.

| Espace | Fonctionnalités principales |
|---|---|
| Pour toi | Recommandations personnalisées selon les préférences et les interactions du membre. |
| Explorer | Recherche par titre, acteur ou réalisateur et filtrage du catalogue. |
| 88 MPH | Découverte de films similaires, exploration par année ou selon une humeur. |
| Mes films | Favoris, films à voir, films rejetés et carnet de séances. |
| Profil | Préférences et statistiques du membre. |
| Administration | Indicateurs d'activité, réglages et évaluation du moteur. |

Le code d'accès à l'administration en démonstration locale est `007`. Il ne doit pas être conservé pour un déploiement accessible à des tiers.

Pour en savoir plus sur les comptes, le moteur et son paramétrage, consulter le [README de l'application](app/README.md).

L'application peut être relancée sans reconstruire le catalogue : les données du catalogue et les interactions enregistrées sont conservées sur disque.

## 🧪 Tests et reproductibilité

### Validation du pipeline

Le script `tests/test_pipeline.sh` vérifie le fonctionnement du pipeline : schéma et intégrité des catalogues, gestion des sources manquantes, options d'exécution et équivalence des résultats entre les modes raw et interim lorsque les sources sont identiques.

Depuis la racine du dépôt, après avoir installé les dépendances et préparé les données, exécuter dans Bash (Git Bash sous Windows) :

```bash
bash tests/test_pipeline.sh
```

Pour exécuter une campagne réduite, sans les scénarios de téléchargement complet :

```bash
FULL=0 bash tests/test_pipeline.sh
```

Le script travaille dans un répertoire temporaire, avec des copies des sources disponibles. Il génère un journal `test_pipeline_*.log` à la racine du dépôt et affiche un bilan des contrôles (`OK`, `KO`, `SKIP`).

La campagne complète nécessite plusieurs exécutions du pipeline et plusieurs téléchargements IMDb. Prévoir un temps d'exécution et un espace disque adaptés.

Les résultats du catalogue dépendent des versions des sources utilisées. La comparaison de deux exécutions suppose donc de disposer des mêmes données d'entrée.

### Validation de l'application et du moteur

La validation du pipeline ne couvre pas les recommandations ni les parcours utilisateur de l'application Streamlit.

La vérification de l'application repose notamment sur la recette des fonctionnalités depuis l'interface. La non-régression du moteur consiste à comparer les résultats de deux versions du code à données, profils et réglages identiques.

L'espace d'administration propose également une évaluation hors ligne du moteur, distincte des tests de non-régression. Les résultats obtenus sur les membres fictifs permettent de comparer des réglages dans un cadre expérimental, mais ne constituent pas une mesure de performance auprès de spectateurs réels.

Le protocole d'évaluation et ses limites sont décrits dans la documentation de l'application.

## 📁 Structure du projet

```text
forward-to-the-past/
├── app/                                # Application Streamlit
│   ├── app.py                          # Point d'entrée de l'application
│   └── README.md                       # Documentation de l'application
├── dashboard/                          # Espace réservé aux tableaux de bord
├── data/
│   ├── raw/                            # Sources brutes IMDb et TMDB
│   ├── interim/                        # Sources réduites générées
│   ├── processed/                      # Catalogue filtré et catalogue final
│   └── supplements/                    # Données complémentaires
├── docs/
│   └── application/
│       ├── GUIDE_DEVELOPPEMENT.md       # Architecture et maintenance
│       └── LIMITES_ET_AMELIORATIONS.md  # Limites et pistes d'évolution
├── notebooks/
│   ├── 01_creation_catalogue.ipynb     # Création et filtrage du catalogue
│   └── 02_enrichissement_catalogue.ipynb # Enrichissement du catalogue
├── src/
│   ├── reduction_sources.py            # Lecture et réduction des sources
│   └── exporter_sources_reduites.py    # Export des fichiers intermédiaires
├── tests/
│   └── test_pipeline.sh               # Tests d'intégration du pipeline
├── .env.example                        # Exemple de variables d'environnement
├── .gitignore                          # Règles d'exclusion Git
├── main.py                             # Point d'entrée du pipeline
├── README.md                           # Documentation du dépôt
└── requirements.txt                    # Dépendances Python
```

Les sources brutes, les fichiers intermédiaires et les catalogues générés sont exclus du suivi Git. La base SQLite, les index de recherche générés et les secrets Streamlit sont également exclus. Les fichiers `.gitkeep` permettent de conserver les dossiers vides dans le dépôt.

## 📖 Documentation

| Document | Contenu |
|---|---|
| [Application Streamlit](app/README.md) | Fonctionnalités, données, architecture et fonctionnement du moteur de recommandation. |
| [Guide de développement](docs/application/GUIDE_DEVELOPPEMENT.md) | Organisation du code, flux d'exécution et points d'intervention. |
| [Limites et améliorations](docs/application/LIMITES_ET_AMELIORATIONS.md) | Limites méthodologiques, risques techniques et pistes d'évolution identifiés. |

## 📚 Sources et usage

- [IMDb Non-Commercial Datasets](https://developer.imdb.com/non-commercial-datasets/) : identifiants, titres, informations sur les films et les personnes, notes et votes. Information courtesy of [IMDb](https://www.imdb.com/).
- [The Movie Database (TMDB)](https://www.themoviedb.org/) : métadonnées, synopsis et affiches. *This product uses the TMDB API but is not endorsed or certified by TMDB.*
- [CNC](https://www.cnc.fr/) : données complémentaires de fréquentation des films en France.

Ce projet est réalisé dans un cadre pédagogique et non commercial. Les membres générés automatiquement et leurs interactions sont fictifs et servent à expérimenter le moteur de recommandation. L'application est un prototype de démonstration.
