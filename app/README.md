# Forward to the Past — Application Streamlit

Forward to the Past est un projet pédagogique de formation Data Analyst, construit autour d'un appel à projets fictif du CNC. L'application prend la forme d'un ciné-club inspiré des années 1980 et de *Retour vers le futur*. Elle permet d'explorer un catalogue de films, de découvrir des œuvres selon ses goûts et de constituer un carnet de séances.

L'objectif est de mettre en pratique l'exploitation d'un catalogue de films, la personnalisation des recommandations et l'analyse des interactions des utilisateurs. L'application s'appuie sur le catalogue produit par le pipeline de données du projet.

## 🚀 Lancement de l'application

L'installation de Python, des dépendances et la reconstruction du catalogue sont décrites dans le [README principal](../README.md).

Depuis la racine du dépôt, avec l'environnement virtuel activé et le catalogue enrichi disponible :

```bash
cd app
python -m streamlit run app.py
```

L'application est accessible à l'adresse `http://localhost:8501`. Au premier lancement sur une base vide, les tables SQLite sont initialisées et les membres fictifs sont générés automatiquement.

### Accès de démonstration

| Accès | Identifiants |
|---|---|
| Profils de démonstration | 8 profils accessibles directement depuis l'accueil |
| Compte Marty | `marty.dubois@example.com` / `retro1985` |
| Autres membres fictifs | Adresses en `@example.com` / `retro1985` |
| Administration | Code de démonstration : `007` |

Il est également possible de créer un compte avec une adresse e-mail et un mot de passe. Les identifiants ci-dessus sont réservés à la démonstration locale du prototype.

## 🎬 Fonctionnalités

| Espace | Fonctionnalités |
|---|---|
| Inscription | Création du compte, choix d'un avatar, préférences cinématographiques et sélection d'au moins trois films aimés. |
| Pour toi | Recommandations personnalisées, tendances, films proches des favoris, découvertes et suggestions issues des goûts de la communauté. |
| Explorer | Recherche par titre français ou original, acteur ou réalisateur ; filtres par genre, période, durée, note et cinéma français. |
| 88 MPH | Recherche de films similaires, exploration par année et découverte de films selon une humeur, avec une animation inspirée de la DeLorean. |
| Fiche film | Synopsis, affiche, casting, réalisation, saga, liens externes, explications de la recommandation et films similaires. |
| Mes films | Favoris, films à voir, films rejetés et carnet de séances (date, lieu, note et avis). |
| Profil | Modification des préférences, avatar, statistiques personnelles, badges, profils aux goûts proches, export et suppression du compte. |
| Administration | Indicateurs d'activité, gestion des membres, réglages du moteur, évaluation, simulations, gestion des avatars et journal des événements. |

L'interface propose également un affichage adapté aux mobiles, activable manuellement depuis un ordinateur.

## 🏗️ Données et architecture

### Catalogue de films

L'application utilise le catalogue enrichi `data/processed/catalogue_enrichi.csv`, composé de 24 colonnes et généré par le pipeline de traitement des données.

Le module donnees/catalogue.py assure la lecture, la validation et la préparation du catalogue. Il contrôle notamment les colonnes obligatoires, les identifiants IMDb et les valeurs numériques avant de construire les caractéristiques utilisées par le moteur : index des acteurs et réalisateurs, scores de qualité et de popularité, représentation vectorielle des synopsis.

L'identifiant IMDb `tconst` constitue la clé de liaison entre le catalogue et les interactions enregistrées dans la base. Pour les calculs, les films disposent également d'une position numérique dans le catalogue chargé en mémoire.

Les synopsis français sont privilégiés pour l'affichage lorsqu'ils sont disponibles ; à défaut, le synopsis original est utilisé. Le moteur vectorise la colonne `overview`, indépendamment de la langue utilisée pour l'affichage.

### Base de données SQLite

Le catalogue reste un fichier CSV, tandis que les données évolutives de l'application sont conservées dans `app/data/fttp.db`. Cette séparation permet de reconstruire les données de référence indépendamment des comptes et des interactions. SQLite permet de gérer ces données relationnelles sans installer de serveur de base de données supplémentaire.

| Table | Rôle |
|---|---|
| `utilisateurs` | Identité, identifiants de connexion, avatar, consentement et statut de démonstration. |
| `preferences` | Genres, décennies, durée, origine et style déclarés par le membre. |
| `interactions` | Films aimés, rejetés, à voir, vus et notes, avec leur date et leur source. |
| `seances` | Carnet de séances : film, date, lieu, note et avis. |
| `evenements` | Connexions, recherches, consultations et actions journalisées. |
| `parametres` | Réglages du moteur enregistrés depuis l'administration. |

La base est créée automatiquement et exclue du versionnement Git. Les interactions sont conservées entre deux démarrages de l'application. La variable d'environnement `FTTP_BDD` permet de choisir un autre fichier SQLite, notamment pour isoler un environnement de test.

### Organisation du code

```text
app/
├── app.py                 # Point d'entrée, navigation et routage des écrans
├── config/                # Chemins, constantes et réglages du moteur
├── donnees/               # Chargement du catalogue et accès à SQLite
├── moteur/                # Profils, recommandations, sélection et évaluation
├── etat/                  # Session, contexte, cache et actions utilisateur
├── demo/                  # Génération des profils et interactions fictifs
├── vues/                  # Écrans de l'application, dont l'administration
├── interface/             # Thème, CSS et composants visuels
├── recherche/             # Génération et intégration de l'index de recherche
├── composants/recherche/  # Composant HTML/JavaScript de recherche prédictive
├── medias/                # Gestion des affiches et des avatars
├── outils/                # Fonctions utilitaires de calcul et de texte
├── static/                # Images, avatars, polices et index générés
├── data/                  # Base SQLite générée à l'exécution
└── .streamlit/            # Configuration Streamlit et exemple de secrets
```

Cette organisation distingue notamment les traitements de données, la logique de recommandation et leur présentation. Les principales bibliothèques utilisées sont Streamlit pour l'interface, Pandas et NumPy pour les transformations et les calculs, scikit-learn pour la vectorisation des textes, SciPy pour les matrices creuses et Plotly pour les graphiques.

## 🧠 Moteur de recommandation

Le moteur combine plusieurs méthodes dans une approche hybride : recommandation basée sur le contenu des films, personnalisation selon les préférences et interactions du membre, et filtrage collaboratif à partir des goûts de la communauté.

Il propose deux modes principaux : trouver des films proches d'un film de référence, ou établir une sélection personnalisée pour un membre.

### Critères et pondération

La plupart des critères sont ramenés à des valeurs comprises entre 0 et 1. Le critère de popularité est centré sur 0 et prend des valeurs comprises entre -1 et 1. Le moteur construit un score par somme pondérée des critères, avec notamment une pénalité liée aux synopsis des films rejetés dans le mode personnalisé. Les réglages de l'administration permettent de modifier l'importance relative des critères sans changer le code.

| Critère | Méthode |
|---|---|
| Genre | Genre commun ou affinité du membre pour chaque genre. |
| Époque et durée | Proximité avec le film de référence ou avec les préférences du membre. |
| Synopsis | Vectorisation TF-IDF et similarité cosinus entre les synopsis. |
| Casting | Acteurs communs, avec une pondération réduisant l'influence des acteurs très présents dans le catalogue. |
| Réalisation | Réalisateurs communs ou appréciés par le membre. |
| Communauté | Similarité des goûts à partir d'une matrice creuse membres × films aimés (favoris et notes d'au moins 4/5). |
| Qualité | Note IMDb pondérée par le nombre de votes, afin de limiter l'influence des notes peu représentatives. |
| Popularité | Rang selon les entrées en salles en France, pour favoriser les succès ou les films moins connus. |
| Origine | Possibilité de favoriser les films français et les coproductions françaises. |

Le score affiché sur 100 est un indicateur relatif construit à partir de ces critères. Il ne représente ni une probabilité d'appréciation ni une mesure de précision du modèle.

### Similarité des synopsis

Le TF-IDF (*Term Frequency – Inverse Document Frequency*) représente chaque synopsis par un vecteur de termes pondérés selon leur fréquence dans le document et leur rareté dans le corpus. Les vecteurs normalisés permettent de calculer la similarité cosinus entre les films.

Cette méthode permet d'exploiter les descriptions textuelles sans modèle préentraîné ni service d'embeddings externe. Elle facilite également l'explication des rapprochements à partir des termes partagés. En revanche, elle mesure surtout une proximité lexicale : deux histoires proches sur le plan sémantique peuvent être mal rapprochées si elles utilisent des mots différents. La configuration actuelle emploie notamment une liste de mots vides anglais.

### Personnalisation et démarrage à froid

Les préférences recueillies à l'inscription et les premiers films aimés fournissent des signaux initiaux pour limiter le problème du *cold start*. Les recommandations évoluent ensuite avec les interactions enregistrées : les favoris et les notes élevées sont des signaux positifs, les films à voir constituent un signal plus faible et les rejets ou les notes basses des signaux négatifs.

Les actions récentes peuvent recevoir davantage de poids. Le réglage de réactivité détermine la décroissance des poids selon le rang chronologique des actions, et non selon le nombre de jours écoulés.

Le filtrage collaboratif complète ces informations en exploitant les films appréciés par des membres aux goûts similaires. Son utilité dépend donc de la quantité et de la qualité des interactions disponibles.

### Sélection finale et diversité

Le classement par score est complété par des règles de sélection : exclusion des films déjà vus selon les réglages, note minimale, prise en compte des sagas et nombre de résultats souhaité.

Un reclassement inspiré de la méthode MMR (*Maximal Marginal Relevance*) permet de rechercher un compromis entre pertinence et diversité. Le calibrage des genres favorise également les genres sous-représentés dans la sélection par rapport aux goûts du membre. Ces mécanismes visent à éviter que les recommandations se limitent systématiquement à son genre dominant ou à des films presque identiques.

## 📊 Données de démonstration et évaluation

### Génération des membres fictifs

Sur une base vide, l'application génère par défaut 180 membres fictifs, dont les huit profils de démonstration. Leurs préférences, favoris, notes, séances et événements sont simulés à partir des caractéristiques du catalogue et de tirages aléatoires.

Depuis `app/`, avec l'environnement virtuel activé, il est possible de régénérer ces membres :

```bash
python -m demo.generation --nb 180 --graine 1985 --reset
```

L'option `--reset` remplace les membres fictifs et leurs données associées, sans supprimer les comptes non fictifs. La graine contrôle les tirages pseudo-aléatoires ; les dates et les sels de hachage des mots de passe ne sont pas pour autant identiques entre deux générations.

### Évaluation hors ligne

L'espace d'administration propose une évaluation du moteur sur les historiques disponibles. Par défaut, jusqu'à 80 membres possédant au moins huit favoris sont sélectionnés. Environ 20 % de leurs favoris sont masqués dans leur profil individuel, puis le moteur tente de les retrouver dans les dix premières recommandations.

Les résultats sont comparés à deux références simples : les films ayant le plus d'entrées en France et une sélection aléatoire. Les indicateurs calculés sont notamment :

- **Taux de réussite @k** : proportion de membres pour lesquels au moins un film masqué est retrouvé.
- **Précision @k** : proportion des k recommandations correspondant aux films masqués.
- **Rappel @k** : proportion des films masqués retrouvés parmi les recommandations.
- **Couverture du catalogue** : proportion de films distincts recommandés sur l'ensemble des membres testés.
- Diversité des genres et popularité moyenne des sélections.

Ces mesures permettent de comparer des réglages dans un cadre expérimental. Elles doivent cependant être interprétées avec précaution :

- Les interactions de démonstration sont synthétiques. Leur génération s'appuie en partie sur les mêmes caractéristiques que le moteur (genre, époque, synopsis, popularité, etc.), ce qui peut favoriser artificiellement ses résultats.
- La matrice communautaire est actuellement construite avant le masquage des favoris. Les interactions masquées ne sont donc pas totalement isolées de l'évaluation ; ce risque de fuite d'information doit être traité avant de considérer les métriques comme une validation indépendante.
- Le protocole porte sur des membres possédant déjà un historique. Il ne mesure pas directement la qualité des premières recommandations pour un nouvel utilisateur sans historique.

Les scores obtenus ne constituent donc pas une preuve de performance auprès d'un public réel. Une évaluation sur des interactions réelles, avec une séparation rigoureuse des données d'apprentissage et de test, serait nécessaire pour approfondir cette validation.

## ⚙️ Mise en cache, recherche et médias

Streamlit réexécute le script lors des interactions avec l'interface. Pour éviter de reconstruire le catalogue et ses représentations à chaque interaction, `st.cache_resource` conserve en mémoire les objets calculés. Le cache du catalogue utilise une empreinte SHA-256 du contenu du CSV ; le cache communautaire utilise une version des interactions. Le catalogue est considéré comme immuable pendant l'exécution de l'application. Toute reconstruction ou modification du catalogue doit être effectuée après l'arrêt de l'application, puis suivie d'un redémarrage.

La recherche prédictive utilise un composant HTML/JavaScript qui filtre directement dans le navigateur un index JSON généré dans `app/static/`. Cette approche évite de relancer Python à chaque caractère saisi. Le nom de l'index dépend des identifiants des films et d'une version interne ; une modification des métadonnées à identifiants constants ne provoque pas nécessairement sa régénération.

Les affiches sont chargées depuis le serveur d'images TMDB. Une image de remplacement (`app/static/affiches/affiche_introuvable.png`) est utilisée en l'absence de chemin valide ou en cas d'échec de chargement prévu par l'interface. Les avatars, les éléments graphiques et les polices sont servis localement. Les polices sous licence OFL sont accompagnées de leurs licences dans `app/static/polices/licences/`.

## 🔐 Sécurité et données personnelles

L'application intègre plusieurs mécanismes de protection adaptés à un prototype : hachage des mots de passe par PBKDF2-SHA256 (600 000 itérations, sel aléatoire), limitation temporaire des tentatives de connexion dans la session, journalisation des tentatives d'accès administrateur, consentement à l'inscription, export JSON et suppression du compte.

Le code administrateur `007` est une valeur de démonstration. Avant tout déploiement accessible à des tiers, il doit être remplacé via `ADMIN_MDP` dans `app/.streamlit/secrets.toml` (à créer à partir de `secrets.toml.exemple`) ou via la variable d'environnement `FTTP_ADMIN_MDP`. Le fichier de secrets et la base SQLite ne doivent pas être versionnés.

Ces dispositions ne constituent ni un audit de sécurité ni une garantie de conformité réglementaire. L'application reste un prototype pédagogique, destiné principalement à la démonstration avec des données fictives.

## 📚 Sources et usage

Le catalogue exploite les données IMDb, TMDB et les données de fréquentation en salles en France utilisées par le pipeline. Leur préparation et leurs modalités d'accès sont décrites dans le [README principal](../README.md).

- [IMDb Non-Commercial Datasets](https://developer.imdb.com/non-commercial-datasets/) — Information courtesy of IMDb, utilisée dans un cadre pédagogique et non commercial.
- [The Movie Database (TMDB)](https://www.themoviedb.org/) — source de métadonnées et d'affiches. *This product uses the TMDB API but is not endorsed or certified by TMDB.*

Forward to the Past est un projet de formation à usage pédagogique et non commercial. Les comptes et interactions générés pour la démonstration ne correspondent pas à des personnes ni à des comportements réels.
