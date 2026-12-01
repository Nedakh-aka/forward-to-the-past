# Forward To The Past — Limites et améliorations

Ce document recense les limites identifiées dans le moteur de recommandation et dans l'application. Les pistes d'amélioration sont organisées selon leur impact sur la pertinence des recommandations, la fiabilité des données et le fonctionnement du prototype.

## 📊 Évaluation du moteur

### Représentativité des données de démonstration

Les interactions des membres fictifs sont générées à partir de préférences simulées. La génération utilise notamment le genre, la décennie, la popularité, la note, la réalisation et la similarité des synopsis, qui interviennent également dans le moteur de recommandation.

Les résultats mesurent donc en partie la capacité du moteur à retrouver les préférences définies par le générateur. Ils ne permettent pas d'estimer directement sa performance auprès de véritables spectateurs.

**Piste d'amélioration :** compléter les mesures quantitatives par des cas de recommandation évalués indépendamment du générateur et, si possible, par des retours de spectateurs volontaires.

### Protocole d'évaluation

L'évaluation masque environ 20 % des films aimés des membres disposant d'au moins huit favoris. Elle mesure la capacité du moteur à retrouver ces films dans ses recommandations, avec deux références simples : les films les plus populaires et une sélection aléatoire.

Ce protocole n'évalue pas directement le démarrage à froid, lorsque le membre dispose de peu ou pas d'interactions. Par ailleurs, la matrice communautaire est construite sur l'ensemble des interactions avant le masquage. Le filtrage collaboratif exclut le membre évalué de ses propres voisins, ce qui empêche une réutilisation directe de ses favoris cachés par ce mécanisme. Les interactions des autres membres restent disponibles, y compris celles qui pourraient être réservées à leur propre évaluation.

**Piste d'amélioration :** définir explicitement les interactions disponibles pour l'apprentissage et celles réservées au test, puis mesurer séparément les performances selon la quantité d'historique disponible. Un découpage temporel pourrait également simuler la recommandation de films avant les interactions futures.

Fichiers concernés : `app/moteur/evaluation.py`, `app/moteur/communaute.py`, `app/demo/generation.py`.

## 🎬 Recommandation et qualité des données

| Constat | Impact | Piste d'amélioration |
|---|---|---|
| Le TF-IDF repose sur les termes présents dans les synopsis. | Des films partageant du vocabulaire peuvent être rapprochés malgré des histoires différentes ; des récits similaires formulés autrement peuvent être éloignés. | Comparer les résultats à une vectorisation sémantique sur des cas de référence indépendants. |
| Les critères et leurs pondérations sont paramétrables. | La pertinence du classement dépend des réglages choisis ; un score élevé ne constitue pas une probabilité d'appréciation. | Étudier la sensibilité aux pondérations et comparer les contributions des différents critères. |
| Les identifiants des acteurs et réalisateurs sont filtrés et dédupliqués indépendamment des noms. | Une donnée source incohérente peut désaligner les listes ou empêcher l'indexation des noms. Risque à vérifier sur le catalogue. | Contrôler la correspondance entre identifiants et noms avant leur transformation. |
| La validation des identifiants IMDb repose sur une expression régulière et un contrôle des doublons. | Selon le type Pandas utilisé, une valeur manquante peut être ignorée par `all()`. Risque à vérifier. | Tester explicitement les valeurs manquantes et les identifiants invalides. |

Fichiers concernés : `app/donnees/catalogue.py`, `app/moteur/recommandation.py`, `app/moteur/selection.py`.

## 🐛 Fiabilité de l'application

| Constat | Impact | Piste d'amélioration |
|---|---|---|
| La clé du cache communautaire ne dépend pas du contenu du catalogue. | Une mise à jour du catalogue peut laisser une matrice associée à d'anciennes positions de films. | Inclure une empreinte du catalogue dans la clé du cache. |
| La version des interactions repose sur leur nombre et leur identifiant maximal. | Une modification de note sans insertion ni suppression peut ne pas déclencher le recalcul de la communauté. | Utiliser un mécanisme de versionnement couvrant également les mises à jour. |
| L'empreinte de l'index de recherche repose sur les identifiants IMDb et une constante de version. | Une modification de titre, d'affiche ou de casting sans changement des identifiants peut laisser un index obsolète. | Calculer l'empreinte à partir des données effectivement indexées. |
| L'initialisation des membres fictifs est déclenchée lorsque la base est vide, sans verrou partagé. | Deux sessions simultanées peuvent tenter de créer les mêmes comptes. Une erreur d'unicité a été observée lors d'un démarrage concurrent ; elle reste à reproduire sur l'application actuelle. | Synchroniser l'initialisation et vérifier à nouveau l'état de la base avant la génération. |
| Le remplacement des images TMDB en erreur repose notamment sur le CSS. | Certains navigateurs, notamment Safari, peuvent ne pas afficher l'image de remplacement lors d'une erreur de chargement. | Vérifier le comportement sur les navigateurs concernés et adapter le mécanisme de repli si nécessaire. |

Les trois risques de cache sont identifiés par lecture du code ; leurs effets restent à reproduire en situation d'utilisation.

## 🛠️ Maintenabilité

| Élément | Amélioration envisagée |
|---|---|
| `app/donnees/catalogue.py` — `Catalogue.__init__()` | Distinguer la préparation des caractéristiques, le calcul des scores, la vectorisation et la construction des index. |
| `app/donnees/catalogue.py` — `lire_catalogue()` | Séparer la lecture, la validation et la transformation des données afin de faciliter les tests ciblés. |
| `app/config/chemins.py` et `app/medias/affiches.py` | Harmoniser les noms des constantes associées à l'image de remplacement. |
| `app/composants/recherche/index.html` | Simplifier la construction des URL d'affiches. |

Des tests ciblés sur les contrats des fonctions et les résultats attendus faciliteront ces évolutions.

## 🌐 Conditions de déploiement

L'application est un prototype pédagogique utilisant des membres fictifs. L'exploitation d'un service public avec des comptes réels nécessiterait des vérifications supplémentaires en matière de sécurité et de protection des données personnelles.

- **Accès administrateur :** configurer un secret propre au déploiement à la place du code de démonstration.
- **Tentatives de connexion :** le blocage repose sur la session Streamlit ; une limitation persistante serait nécessaire pour un service public.
- **Inscription :** le mot de passe est conservé temporairement en mémoire pendant les étapes de création du compte ; une révision du traitement des secrets serait souhaitable avant un usage réel.
- **Données du catalogue :** vérifier les conditions de redistribution d'IMDb et de TMDB avant toute publication du CSV généré. L'attribution des sources ne suffit pas à établir un droit de redistribution.
- **Hébergement :** la base SQLite et l'index de recherche nécessitent des emplacements accessibles en écriture. La persistance des fichiers dépend de l'environnement de déploiement.

## Priorités d'amélioration

La validation du protocole d'évaluation et la pertinence des recommandations constituent les principaux sujets d'étude. Les risques liés au cache et à l'intégrité des données sont à examiner avant de stabiliser le fonctionnement du moteur. Les améliorations d'architecture pourront ensuite être menées progressivement, avec des tests adaptés à chaque modification.
