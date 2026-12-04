# Forward to the Past

Projet collectif réalisé dans le cadre de la formation Data Analyst de la Wild Code School, en réponse à un appel à projets fictif du CNC.

Forward to the Past propose un ciné-club destiné à favoriser la transmission du patrimoine cinématographique entre les générations. L'application permet de retrouver des films, de découvrir des œuvres similaires et de constituer des recommandations personnalisées à partir des goûts des spectateurs.

La branche `main` contient la version V13 de l'application et le catalogue utilisé pour la démonstration.

## Installation et lancement

### Prérequis

- Git
- Python 3.12
- Une connexion Internet pour l'installation des dépendances et l'affichage des affiches TMDB non disponibles localement.

Cloner le dépôt :

```bash
git clone https://github.com/Nedakh-aka/forward-to-the-past.git
cd forward-to-the-past
```

Créer et activer un environnement virtuel sous Windows (PowerShell) :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Sous Linux ou macOS :

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Installer les dépendances et lancer l'application :

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

L'application est accessible à l'adresse http://localhost:8501.

Le catalogue et les vecteurs de synopsis sont fournis dans le dépôt. Aucune clé API Voyage n'est nécessaire pour lancer l'application. La base SQLite est créée automatiquement au premier lancement avec des profils fictifs.

## Catalogue

Le fichier `data/Catalogue_CNC_VF.csv` contient 7 356 films et 53 colonnes, sur la période 1960–2016. Il rassemble notamment les titres, années de sortie, durées, genres, notes, nombres de votes, entrées en France, origines de production, acteurs, réalisateurs, synopsis et mots-clés.

L'identifiant IMDb `tconst` permet d'identifier les films dans le catalogue et de les relier aux interactions des membres.

Les sources documentées pour le catalogue sont :

- [IMDb Non-Commercial Datasets](https://developer.imdb.com/non-commercial-datasets/) : titres, notes, votes, casting et réalisation.
- [TMDB](https://www.themoviedb.org/) : synopsis, affiches et métadonnées complémentaires.
- [Wikidata](https://www.wikidata.org/) : identifiants et informations complémentaires.
- [CNC](https://www.cnc.fr/) : données relatives aux films et aux entrées en salles en France.

La provenance détaillée des données complémentaires d'entrées et les règles de rapprochement entre sources restent à documenter. Le catalogue est livré sous sa forme finale ; la branche `main` ne contient pas les notebooks permettant de reproduire intégralement sa construction.

## Moteur de recommandation

Le moteur propose deux modes : la recommandation de films similaires à un film de référence et la recommandation personnalisée selon les préférences et interactions d'un membre.

Il combine plusieurs critères au moyen d'un score pondéré :

| Critère | Méthode |
|---|---|
| Genre | Genre commun ou affinité du membre |
| Époque et durée | Proximité des caractéristiques ou préférences du membre |
| Histoire | Similarité des représentations vectorielles des synopsis |
| Casting | Acteurs communs ou appréciés, pondérés selon leur fréquence dans le catalogue |
| Réalisation | Réalisateurs communs ou appréciés |
| Communauté | Filtrage collaboratif à partir des interactions des membres |
| Qualité | Note IMDb pondérée par le nombre de votes |
| Popularité | Score fondé sur les entrées en France |
| Origine | Bonus paramétrable pour les productions et coproductions françaises |

Les pondérations sont définies manuellement et modifiables depuis l'administration. Le mode personnalisé tient également compte des rejets et de la récence des interactions. La sélection applique des règles de filtrage, de diversification (MMR), de calibrage des goûts et de gestion des sagas.

Le score affiché est ramené sur une échelle de 0 à 99 ; il ne représente pas une probabilité d'appréciation du film.

### Représentation des synopsis

La V13 utilise des vecteurs de 2 048 dimensions calculés hors de l'application à l'aide du modèle préentraîné `voyage-4-large`, à partir des synopsis français, des synopsis source et des mots-clés TMDB.

- `data/vecteurs_voyage4large.npz` : identifiants IMDb et matrice des vecteurs.
- `data/vecteurs_voyage4large.json` : manifeste du modèle, du corpus et des empreintes SHA-256.

Au chargement, l'application contrôle la conformité des fichiers, aligne les vecteurs sur les identifiants du catalogue, puis les recentre et les normalise. La ressemblance est calculée par produit scalaire, avec les valeurs négatives ramenées à zéro.

Si les fichiers sont absents ou déclarés non conformes lors du chargement, le moteur utilise une représentation TF-IDF des synopsis source. Le mode effectivement utilisé est indiqué dans l'onglet Qualité du moteur de l'administration.

Le modèle Voyage n'est ni entraîné ni exécuté par l'application.

## Fonctionnalités

| Espace | Description |
|---|---|
| Accueil et inscription | Profils de démonstration, création de compte et préférences initiales |
| Pour toi | Recommandations personnalisées |
| Explorer | Recherche par titre, acteur ou réalisateur et filtres du catalogue |
| 88 MPH | Films similaires, exploration par année ou selon une humeur |
| Fiche film | Informations, synopsis, affiche, réactions et films proches |
| Mes films | Favoris, films à voir, films rejetés et carnet de séances |
| Profil | Préférences et statistiques du membre |
| Administration | Indicateurs d'activité, gestion des membres, réglages et évaluation du moteur |

L'interface propose également un affichage adapté aux mobiles.

## Accès de démonstration

| Accès | Identifiants |
|---|---|
| Profils fictifs | Huit profils accessibles directement depuis l'accueil |
| Connexion par formulaire | `marty.dubois@example.com` / `retro1985` |
| Administration locale | `007` |

Ces accès sont réservés à la démonstration. La base `data/fttp.db` et les secrets locaux ne sont pas versionnés. Pour modifier le code d'administration, utiliser `.streamlit/secrets.toml` (à partir du fichier `.streamlit/secrets.toml.exemple`) ou la variable d'environnement `FTTP_ADMIN_MDP`.

## Évaluation et tests

L'espace d'administration propose une évaluation hors ligne : une partie des films aimés est masquée dans le profil des membres testés, puis les recommandations sont comparées à deux références simples (films les plus populaires et sélection aléatoire). Les indicateurs incluent le taux de réussite, la précision, le rappel et la couverture du catalogue.

Les contrôles de livraison de la V13 peuvent être exécutés depuis la racine du dépôt :

```bash
python -m unittest discover -s controle_v13 -p test_livraison.py -v
```

Pour lancer la suite étendue :

```bash
python -m pip install pytest
python -m pytest controle_v13 -q
```

Certains tests de comparaison nécessitent une version de référence externe. Les modalités du kit de non-régression historique figurent dans [controle_fttp/LISEZMOI.md](controle_fttp/LISEZMOI.md).

## Limites

- Les pondérations et les règles de classement reposent sur des choix manuels. Leur pertinence n'a pas été établie par une optimisation sur des données de spectateurs réels.
- L'évaluation sur des profils fictifs renseigne sur le comportement du moteur dans ce cadre expérimental, mais ne valide pas sa pertinence auprès du public du cinéma.
- Les genres différents ne disposent pas d'une mesure spécifique de proximité entre eux.
- Le passage de TF-IDF à Voyage-4-large ne constitue pas, à lui seul, une démonstration d'amélioration des recommandations finales.
- Le modèle Voyage est identifié par un alias API ; la révision exacte de ses poids n'est pas exposée dans le manifeste.

Après modification du catalogue, arrêter puis relancer l'application. Si les métadonnées changent sans modification des identifiants IMDb, supprimer également les fichiers `static/recherche_*.json` afin de régénérer l'index de recherche.

## Structure du dépôt

```text
forward-to-the-past/
├── app.py              # Point d'entrée Streamlit
├── config/             # Configuration et paramètres
├── donnees/            # Catalogue, vecteurs et accès SQLite
├── moteur/             # Calcul, sélection et évaluation des recommandations
├── etat/               # Cache, contexte et état de session
├── vues/               # Écrans et administration
├── interface/          # Composants d'affichage et styles CSS
├── recherche/          # Index et recherche prédictive
├── composants/         # Composants HTML/JavaScript
├── medias/             # Affiches et avatars
├── demo/               # Génération des profils fictifs
├── outils/             # Fonctions utilitaires
├── data/               # Catalogue et vecteurs livrés
├── static/             # Ressources graphiques et sonores
├── controle_v13/       # Tests de livraison et du moteur V13
├── controle_fttp/      # Kit de non-régression historique
├── .streamlit/         # Configuration Streamlit
├── LISEZMOI_CODE.md    # Documentation technique complémentaire
└── requirements.txt   # Dépendances Python
```

La branche [`v10.5-refactorisee`](https://github.com/Nedakh-aka/forward-to-the-past/tree/v10.5-refactorisee) conserve un état distinct du projet, comprenant un pipeline de construction du catalogue et une refactorisation du moteur antérieur. Elle ne constitue pas le pipeline de génération du catalogue V13.

## Sources et conditions d'utilisation

Projet pédagogique à vocation non commerciale. Les conditions d'utilisation et de redistribution des données, des vecteurs et des ressources graphiques et sonores doivent être vérifiées avant toute diffusion publique ou exploitation du projet.

Information courtesy of [IMDb](https://www.imdb.com/).

This product uses the TMDB API but is not endorsed or certified by TMDB.

L'application est un prototype pédagogique et ne constitue pas un service prêt pour une exploitation publique avec des comptes réels.
