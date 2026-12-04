# Forward to the Past — Limites et améliorations

Ce document recense les limites identifiées dans le moteur de recommandation et dans l'application. Les pistes d'amélioration portent sur la pertinence des recommandations, la fiabilité des données et le fonctionnement du prototype.

## 📊 Évaluation du moteur

### Représentativité des données de démonstration

Les interactions des membres fictifs sont générées à partir de préférences simulées. La génération utilise notamment le genre, la décennie, la popularité, la note, la réalisation et la similarité des synopsis, qui interviennent également dans le moteur de recommandation.

Les résultats mesurent donc en partie la capacité du moteur à retrouver les préférences définies par le générateur. Ils ne permettent pas d'estimer directement sa performance auprès de véritables spectateurs.

**Piste d'amélioration :** compléter les mesures quantitatives par des cas de recommandation évalués indépendamment du générateur et, si possible, par des retours de spectateurs volontaires.

### Protocole d'évaluation

L'évaluation masque environ 20 % des films aimés des membres disposant d'au moins huit favoris. Elle mesure la capacité du moteur à retrouver ces films dans ses recommandations, avec deux références simples : les films les plus populaires et une sélection aléatoire.

Ce protocole n'évalue pas directement le démarrage à froid, lorsque le membre dispose de peu ou pas d'interactions. La matrice communautaire est construite sur l'ensemble des interactions avant le masquage. Le filtrage collaboratif exclut le membre évalué de ses propres voisins, mais les interactions des autres membres restent disponibles, y compris celles qui pourraient être réservées à leur propre évaluation.

**Piste d'amélioration :** définir explicitement les interactions disponibles pour l'apprentissage et celles réservées au test, puis mesurer séparément les performances selon la quantité d'historique disponible. Un découpage temporel pourrait également simuler la recommandation de films avant les interactions futures. Les méthodes de référence gagneraient à être comparées au moteur sur un même ensemble de films admissibles, notamment lorsque le réglage de note minimale est actif.

Fichiers concernés : `app/moteur/evaluation.py`, `app/moteur/communaute.py`, `app/demo/generation.py`.

## 🎬 Recommandation et qualité des données

### Pertinence et sélection des films

| Constat | Impact | Piste d'amélioration |
|---|---|---|
| Le TF-IDF repose sur les termes présents dans les synopsis. | Des films partageant du vocabulaire peuvent être rapprochés malgré des histoires différentes ; des récits similaires formulés autrement peuvent être éloignés. | Comparer les résultats à une vectorisation sémantique sur des cas de référence indépendants. |
| Les critères et leurs pondérations sont paramétrables. Les coefficients algorithmiques sont centralisés dans `config/reglages_moteur.py`. | Leur centralisation facilite les modifications mais ne démontre pas la pertinence des valeurs retenues. | Étudier la sensibilité aux pondérations, aux forces des interactions et aux coefficients de diversité et de calibrage. |
| Le score affiché est borné entre 0 et 99. | Le plafonnement peut masquer des différences entre scores élevés ; un score élevé ne constitue pas une probabilité d'appréciation. | Définir la signification attendue du score affiché et vérifier la pertinence de sa normalisation et de son plafonnement. |
| La redondance utilisée pour la diversification combine genre, synopsis et saga, puis est bornée entre 0 et 1. | Plusieurs combinaisons de ressemblances peuvent atteindre la même valeur maximale, ce qui réduit leur pouvoir discriminant. | Étudier la distribution des redondances et comparer différentes pondérations ou normalisations. |
| Le calibrage retient les genres représentant au moins 6 % des goûts, puis renormalise leurs proportions. | Les affinités minoritaires sous ce seuil ne participent pas au calibrage, même si elles peuvent encore contribuer au score. | Étudier l'effet du seuil sur la diversité et la représentation des goûts minoritaires. |
| La présélection limite le nombre de candidats avant la diversification. | Des films admissibles hors de cette présélection peuvent ne jamais être considérés par le reclassement. | Mesurer le compromis entre coût de calcul, couverture et pertinence en faisant varier la taille de la présélection. |

### Intégrité et traitement des données

Le chargement du catalogue distingue la validation de la structure, la préparation des colonnes et la validation des valeurs. Les identifiants IMDb manquants ou dupliqués, les incohérences de longueur entre listes d'identifiants et de noms, ainsi que plusieurs anomalies numériques sont explicitement contrôlés.

| Constat | Impact | Piste d'amélioration |
|---|---|---|
| Les contrôles des identifiants IMDb portent notamment sur leur présence et leur unicité pour les films, mais ne vérifient pas explicitement leur format. | Un identifiant mal formé peut être accepté et compromettre les rapprochements ou les liens externes. | Vérifier les formats attendus des identifiants de films et de personnes. |
| L'égalité des longueurs des listes de noms et d'identifiants ne garantit pas la correspondance de leurs éléments. | Une association erronée peut subsister malgré la validation structurelle. | Contrôler la cohérence des associations entre identifiants et noms dans les sources, ainsi que les doublons éventuels. |
| Les genres inconnus sont représentés par le code `-1` et exclus du calcul des affinités par genre. La redondance compare directement les codes de genre. | Deux films sans genre connu peuvent être considérés comme partageant un genre lors de la diversification. | Distinguer une information absente d'une similarité effective entre genres. |

Fichiers concernés : `app/donnees/catalogue.py`, `app/moteur/profil_membre.py`, `app/moteur/recommandation.py`, `app/moteur/selection.py`, `app/config/reglages_moteur.py`.

## 🐛 Fiabilité de l'application

| Constat | Impact | Piste d'amélioration |
|---|---|---|
| Le catalogue est considéré comme immuable pendant l'exécution ; la clé du cache communautaire ne dépend pas de son contenu. | Une modification à chaud du catalogue, contraire à ce contrat, peut laisser une matrice associée à d'anciennes positions de films. | Arrêter l'application avant toute reconstruction du catalogue et la redémarrer ensuite. Inclure une empreinte du catalogue dans la clé du cache si une mise à jour à chaud devient nécessaire. |
| La version des interactions repose sur leur nombre et leur identifiant maximal. | Une modification de note sans insertion ni suppression peut ne pas déclencher le recalcul de la communauté. | Utiliser un mécanisme de versionnement couvrant également les mises à jour. |
| L'empreinte de l'index de recherche repose sur les identifiants IMDb et la constante `VERSION_INDEX`. | Une modification de titre, d'affiche ou de casting sans changement des identifiants peut laisser un index obsolète, même après redémarrage. | Calculer l'empreinte à partir des données effectivement indexées. En attendant, supprimer les index générés concernés ou modifier `VERSION_INDEX` avant leur régénération. |
| Les règles d'interaction ne sont pas entièrement symétriques : l'ajout d'une réaction retire le film de la liste « À voir », mais l'ajout à cette liste ne retire pas les réactions existantes. Noter un film le marque comme vu sans nécessairement le retirer de cette liste. | Des états peuvent coexister sans que leur signification métier soit explicitement définie. | Définir les transitions autorisées entre les interactions et les couvrir par des tests. |
| L'initialisation des membres fictifs est déclenchée lorsque la base est vide, sans verrou partagé. | Deux sessions simultanées peuvent tenter de créer les mêmes comptes. Une erreur d'unicité a été observée lors d'un démarrage concurrent ; elle reste à reproduire sur l'application actuelle. | Synchroniser l'initialisation et vérifier à nouveau l'état de la base avant la génération. |
| Le remplacement des images TMDB en erreur repose notamment sur le CSS. | Certains navigateurs, notamment Safari, peuvent ne pas afficher l'image de remplacement lors d'une erreur de chargement. | Vérifier le comportement sur les navigateurs concernés et adapter le mécanisme de repli si nécessaire. |

Les risques liés aux caches et aux transitions d'interactions sont identifiés par lecture du code. Leur impact doit être vérifié sur des scénarios d'utilisation représentatifs.

## 🛠️ Maintenabilité

La lecture, la validation et la préparation du catalogue sont séparées. La construction des caractéristiques numériques, la vectorisation et l'indexation sont également réparties entre des méthodes dédiées. Les coefficients du moteur sont regroupés dans sa configuration.

| Élément | Amélioration envisagée |
|---|---|
| Contrats des modules de données et du moteur | Versionner des tests unitaires et d'intégration reproductibles couvrant les entrées valides, les données invalides et les cas limites. |
| Campagnes de non-régression | Conserver des jeux de test déterministes, des résultats de référence et des critères de comparaison explicites. Distinguer la non-régression fonctionnelle de l'évaluation de la pertinence des recommandations. |
| `app/config/chemins.py` et `app/medias/affiches.py` | Harmoniser les noms des constantes associées à l'image de remplacement. |
| `app/composants/recherche/index.html` | Simplifier la construction des URL d'affiches. |

## 🌐 Conditions de déploiement

L'application est un prototype pédagogique utilisant des membres fictifs. L'exploitation d'un service public avec des comptes réels nécessiterait des vérifications supplémentaires en matière de sécurité et de protection des données personnelles.

- **Accès administrateur :** configurer un secret propre au déploiement à la place du code de démonstration.
- **Tentatives de connexion :** le blocage repose sur la session Streamlit ; une limitation persistante serait nécessaire pour un service public.
- **Inscription :** le mot de passe est conservé temporairement en mémoire pendant les étapes de création du compte ; une révision du traitement des secrets serait souhaitable avant un usage réel.
- **Données du catalogue :** vérifier les conditions de redistribution d'IMDb et de TMDB avant toute publication du CSV généré. L'attribution des sources ne suffit pas à établir un droit de redistribution.
- **Hébergement :** la base SQLite et l'index de recherche nécessitent des emplacements accessibles en écriture. La persistance des fichiers dépend de l'environnement de déploiement.

## Priorités d'amélioration

La validation du protocole d'évaluation et l'étude de la pertinence des recommandations constituent les principaux sujets d'étude. La fiabilité des mécanismes de cache, l'intégrité des données et la définition des règles d'interaction sont à examiner parallèlement. La mise en place de tests reproductibles doit accompagner ces évolutions afin de distinguer les changements de comportement attendus des régressions involontaires.

Les conditions de déploiement doivent être examinées avant toute ouverture du prototype à un public réel.
