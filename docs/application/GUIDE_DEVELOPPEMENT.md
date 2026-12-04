# Forward to the Past — Guide de développement

Ce guide présente l'organisation du code de l'application Streamlit et les principaux points d'intervention pour faire évoluer ses fonctionnalités. Le [README de l'application](../../app/README.md) décrit le moteur de recommandation, les données et le lancement du projet.

Les chemins des modules Python et des ressources mentionnés dans ce guide sont relatifs au dossier `app/`, sauf indication contraire.

## 🏗️ Principes d'architecture

`app.py` est le point d'entrée de l'application. Il initialise la session, charge le catalogue, initialise la base SQLite et construit le contexte transmis à l'écran demandé. Si la base ne contient aucun membre, les données de démonstration sont générées.

Les vues assemblent les composants d'interface et sollicitent le moteur de recommandation. Les modules de données prennent en charge la lecture du catalogue et les opérations sur SQLite. La configuration et les fonctions utilitaires sont partagées entre ces différentes parties de l'application.

Le schéma suivant présente les principales relations entre les modules.

```mermaid
flowchart TD
    APP["app.py"] --> VUES["vues/ et vues/admin/"]
    APP --> ETAT["etat/"]
    APP --> DEMO["demo/"]
    APP --> DON["donnees/"]
    VUES --> INTER["interface/"]
    VUES --> RECH["recherche/"]
    VUES --> MOT["moteur/"]
    VUES --> ETAT
    INTER --> ETAT
    INTER --> MOT
    INTER --> MED["medias/"]
    RECH --> MED
    ETAT --> MOT
    ETAT --> DON
    DEMO --> DON
    DEMO --> MED
    MOT --> DON
    DON --> BASE["config/ et outils/"]
    MOT --> BASE
    MED --> BASE
    DON --- CSV[("data/processed/catalogue_enrichi.csv")]
    DON <-->|"Lecture et écriture"| BDD[("app/data/fttp.db")]
    RECH --> JS["composants/recherche/index.html"]
    RECH --> IDX["app/static/recherche_*.json"]
```

Les chemins du CSV, de la base et des ressources générées dans le schéma sont relatifs à la racine du dépôt. Les liens représentent les principales dépendances et les accès aux données.

## 🔄 Flux de données et d'exécution

Le fonctionnement de Streamlit repose sur la réexécution du script lors des interactions avec l'interface. Les callbacks traitent les actions des widgets avant le nouvel affichage. `st.session_state` conserve notamment l'identifiant du membre connecté, la page active et les choix d'affichage pendant la session.

Trois objets jouent un rôle central :

| Objet | Module | Rôle |
|---|---|---|
| `Catalogue` | `donnees/catalogue.py` | Films chargés en mémoire, caractéristiques numériques, index et vecteurs TF-IDF. |
| `Communaute` | `moteur/communaute.py` | Représentation des interactions collectives pour le filtrage collaboratif et les tendances. |
| `Ctx` | `etat/contexte.py` | Catalogue, communauté, réglages, informations et profil du membre connecté, transmis aux vues. |

Le catalogue et la communauté sont mis en cache dans `etat/cache.py`. Le contexte est reconstruit lors d'une nouvelle exécution complète de `app.py` afin de prendre en compte les informations du membre et les réglages du moteur.

Le chargement du catalogue distingue la validation de la structure du CSV, la préparation des colonnes et la validation des données. La construction de l'objet `Catalogue` intervient après ces contrôles et prépare les caractéristiques, les scores, les vecteurs TF-IDF et les index nécessaires au moteur et à la recherche.

L'identifiant `tconst` est la clé utilisée pour relier les films aux interactions SQLite. Dans les calculs du moteur, `Catalogue.position` associe cet identifiant à la position du film dans les tableaux et les matrices NumPy/SciPy. Ces positions dépendent du catalogue chargé en mémoire. Le catalogue est considéré comme immuable pendant l'exécution de l'application : sa modification ou sa reconstruction nécessite l'arrêt puis le redémarrage de l'application.

## ❤️ Exemple : ajouter un film aux favoris

Le parcours suivant illustre le traitement d'un clic sur une carte film, puis l'actualisation des recommandations de la page « Pour toi ».

| Étape | Module et fonction | Traitement |
|---:|---|---|
| 1 | `interface/cartes.py` — `reactions()` | Le bouton déclenche le callback associé au film. |
| 2 | `etat/actions.py` — `basculer()` | Récupère le membre connecté et transmet son identifiant, le `tconst` et le type d'interaction. |
| 3 | `donnees/interactions.py` — `basculer()` | Ajoute ou retire le favori dans SQLite. Lors d'un ajout, retire le rejet et l'inscription éventuelle à la liste « À voir » pour ce film. |
| 4 | `donnees/journal.py` — `journaliser()` ; `etat/actions.py` — `annoncer()` | Journalise l'action et place le message de confirmation dans la session. |
| 5 | `app.py` — `main()` | Streamlit réexécute le script. |
| 6 | `etat/cache.py` — `communaute()` | Récupère la communauté en cache ou la recalcule selon la version des interactions. |
| 7 | `etat/contexte.py` — `construire()` | Relit les préférences et interactions du membre ; `profil_membre()` reconstruit son profil. |
| 8 | `vues/accueil.py` — `afficher()` ; `moteur/recommandation.py` — `pour_toi()` | Calcule les scores des films à partir du profil actualisé. |
| 9 | `moteur/selection.py` — `selectionner()` | Applique les règles de sélection et de diversification. |
| 10 | `interface/cartes.py` — `grille()` | Affiche la sélection ; les explications des recommandations proviennent de `moteur/explications.py`. |

Le message de confirmation est affiché par `afficher_toasts()` dans `app.py`, après la reconstruction du contexte et avant l'affichage de la vue.

## 🛠️ Où intervenir dans le code

### Données et moteur de recommandation

| Modification | Module | Point d'entrée |
|---|---|---|
| Emplacement du catalogue ou de la base | `config/chemins.py` | `CHEMIN_CATALOGUE`, `BDD_PAR_DEFAUT` |
| Colonnes attendues, validation et préparation du catalogue | `config/catalogue.py`, `donnees/catalogue.py` | `COLONNES_REQUISES`, `lire_catalogue()`, `_valider_structure()`, `_preparer_colonnes()`, `_valider_donnees()` |
| Calcul de la popularité et de la qualité | `donnees/catalogue.py` | `Catalogue._calculer_popularite()`, `Catalogue._calculer_qualite()` |
| Vectorisation des synopsis | `donnees/catalogue.py` | `Catalogue._vectoriser_resumes()`, `sim_resume()`, `termes_communs()` |
| Structure de la base SQLite | `donnees/base.py` | `SCHEMA`, `initialiser()` |
| Gestion des réactions et notes | `donnees/interactions.py` | `basculer()`, `noter()` |
| Valeurs par défaut et réglages du moteur | `config/reglages_moteur.py` | `PARAMS_DEFAUT`, `REGLAGES`, `PRESETS` |
| Coefficients et seuils algorithmiques | `config/reglages_moteur.py` | Constantes du profil, des recommandations, de la sélection, des explications et de l'évaluation |
| Calcul des critères et des scores | `moteur/recommandation.py` | `similaires()`, `pour_toi()`, fonctions `_critere_*` et `_criteres_*` |
| Préférences, répartition des goûts et récence des interactions | `moteur/profil_membre.py` | `profil_membre()`, `distribution_gouts_genres()`, `poids_recence()` |
| Filtrage collaboratif | `moteur/communaute.py` | `Communaute` |
| Diversité, calibrage et sagas | `moteur/selection.py` | `selectionner()`, `_preselectionner_candidats()`, `_choix_diversifie()`, `_regle_saga()` |
| Explications des recommandations | `moteur/explications.py` | `pourquoi()` |
| Évaluation du moteur | `moteur/evaluation.py` | `evaluer()` |
| Profils et interactions synthétiques | `demo/profils.py`, `demo/generation.py` | `DEMOS`, `TRIBUS`, `generer()` |

Les paramètres modifiables depuis l'administration et les constantes algorithmiques sont distingués dans `config/reglages_moteur.py`. Les premiers définissent les réglages accessibles à l'administrateur ; les secondes définissent les coefficients, seuils et autres valeurs utilisés dans les calculs du moteur. Les modifications de ces constantes nécessitent une intervention dans le code.

### Interface et navigation

| Modification | Module ou dossier |
|---|---|
| Pages et navigation | `app.py` (`PAGES`), `etat/navigation.py`, `vues/` |
| Rubriques de recommandations de l'accueil | `vues/accueil.py` |
| Onglets d'administration | `vues/admin/__init__.py`, `vues/admin/onglet_*.py` |
| Cartes de films et réactions | `interface/cartes.py`, `config/messages.py` |
| Couleurs, polices et styles | `interface/style/`, `interface/theme.py`, `config/affichage.py` |
| Affichage mobile | `interface/style/mobile.css`, `config/affichage.py` |
| Libellés et listes de choix | `config/libelles.py` |
| Affiches et avatars | `medias/affiches.py`, `medias/avatars.py` |
| Recherche prédictive | `recherche/index.py`, `recherche/__init__.py`, `composants/recherche/index.html` |

## ⚠️ Points de vigilance techniques

- **Cache :** les arguments préfixés par `_` sont exclus de la clé de cache Streamlit. Le catalogue est identifié par le SHA-256 du CSV, tandis que la communauté est identifiée par le nombre d'interactions et leur identifiant maximal. Le catalogue ne doit pas être modifié pendant l'exécution de l'application, car la clé du cache communautaire ne dépend pas de son contenu. Une modification de note existante peut également ne pas déclencher le recalcul de la communauté.
- **Index de recherche :** le JSON utilise des listes ordonnées pour représenter les films et les personnes. Toute modification de leur structure implique une adaptation du JavaScript. Le nom du fichier dépend des `tconst` et de la constante `VERSION_INDEX` dans `recherche/index.py` ; une modification des métadonnées à identifiants constants peut nécessiter une régénération explicite, même après un redémarrage de l'application. La modification de `VERSION_INDEX` permet de forcer cette régénération.
- **Interface Streamlit :** certaines clés de widgets, certains libellés et le nom du composant `recherche.fttp_recherche` sont utilisés par les sélecteurs CSS. Leur modification peut affecter le style ou la conservation de l'état de session. L'ordre des fichiers CSS assemblés dans `interface/theme.py` détermine la cascade des styles.
- **Ressources statiques :** Streamlit sert le dossier `static/` à l'adresse relative `app/static/`. Les chemins des ressources sont centralisés dans `config/chemins.py`.
- **Base de développement :** la variable d'environnement `FTTP_BDD` permet de travailler sur un fichier SQLite distinct. Les changements de schéma et la régénération des membres fictifs peuvent ainsi être testés sur une base dédiée.
- **Reproductibilité :** la graine de `demo/generation.py` contrôle les tirages pseudo-aléatoires. Modifier leur ordre ou les caractéristiques utilisées pour générer les préférences et les interactions peut modifier les résultats des expériences sur les profils fictifs.
