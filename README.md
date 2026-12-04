# 🍿 Forward To The Past · ciné-club · V13

**V13 · 03/12/2026.** Le critère « Histoire » utilise Voyage-4-large sur les 7 356 films du catalogue, avec 2 048 dimensions. Le moteur lit les vecteurs dans `data/`. Pour lancer cette version, décompresse le ZIP et suis la section de lancement ci-dessous.

Version 12.1.1 (03/12/2026) · corrections d'affichage **mobile** : bandeau sur une ligne (membre en avatar), genre des cartes et libellés non coupés, hauteur du cadran temporel, bandeau et barre du bas fixes pendant le fondu.

**Version 12.1** (02/12/2026) · nouveautés **d'interface** (le moteur ne change pas) : retour en haut de page sans saut, **titres « Ligne de fuite »** (logo, titre, filet, sous-titre), animations (titres, cartes, réactions), **cadran temporel** pour choisir l'année de destination, convecteur affiché dès le chargement, et **sons** (thème au premier clic, réactions ❤️ 🤮, cadran) avec interrupteur « Son ». Détails et limites : section « Historique des versions » en bas de ce fichier.

Version 12 (01/12/2026) · nouveauté : le critère « 📖 Histoire » compare le **sens** des synopsis (vecteurs du modèle Voyage-4-nano, synopsis FR + synopsis original + mots-clés TMDB, 2 048 dimensions, calculés hors de l'app) au lieu des mots du résumé anglais (TF-IDF). Fichiers `data/vecteurs_voyage4nano.npz` et `.json` ; sans eux, retour automatique au TF-IDF de la V10.5. Détails : section « Historique des versions » en bas de ce fichier.

Version 10.5 (30/11/2026) · nouveautés : base `data/Catalogue_CNC_VF.csv` enrichie (53 colonnes, 7 356 films : résumés complets, origine de production recalculée, sagas revues, 29 colonnes nouvelles pour la suite du projet).

Version 10.4 (27/11/2026) · nouveautés : base `data/Catalogue_CNC_VF.csv` (synopsis en français, 10 acteurs par film), affiche « introuvable » pour les films sans jaquette ou en erreur TMDB, bouton Mobile et « ? » cliquables sur Streamlit Cloud.

Version 9.1 (23/11/2026) · nouveautés : 6 corrections.

Application Streamlit du Projet 2 (appel à projets CNC) : ciné-club rétro 80s avec **inscription façon Spotify/Netflix**, **moteur de recommandation personnalisé**, **carnet de séance**, **version mobile** et **espace admin** pour piloter le moteur.

## 📚 Où trouver quoi

| Besoin | Où |
|---|---|
| Lancer l'app, écrans, moteur, données, sécurité | ce fichier |
| Comprendre et modifier le code, changer l'apparence | `LISEZMOI_CODE.md` |
| Contrôle de non-régression | `controle_fttp/LISEZMOI.md` |
| Nouveautés, contrôles et **limites connues** par version | section « Historique des versions » en bas de ce fichier |

Liens du projet pour les versions publiées précédemment : https://github.com/JulienLecomteGit/Forward-To-The-Past · https://forward-to-the-past.streamlit.app/

---

## ⚡ Lignes de commande (terminal VS Code : Terminal › Nouveau terminal)

```powershell
# 1. Se placer dans le dossier du projet
cd "C:\chemin\vers\Forward_To_The_Past_V13"

# 2. Créer l'environnement virtuel (une seule fois)
py -3.12 -m venv .venv

# 3. Activer l'environnement (à chaque nouveau terminal)
.\.venv\Scripts\Activate.ps1

# 4. Installer les librairies (une seule fois)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 5. Lancer l'app → http://localhost:8501   (Ctrl+C pour arrêter)
python -m streamlit run app.py
```

| Option | Commande |
|---|---|
| Activation bloquée par Windows | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (une seule fois), puis refaire l'étape 3 |
| Tester sur le téléphone (même Wi-Fi) | `python -m streamlit run app.py --server.address 0.0.0.0` puis `http://IP-DU-PC:8501` sur le téléphone (`ipconfig` donne l'IP) |
| Port 8501 déjà pris | `python -m streamlit run app.py --server.port 8502` |
| Recréer les membres fictifs | `python -m demo.generation --nb 180 --reset` |
| Base neuve | supprimer `data/fttp.db` puis relancer l'app (recréée automatiquement) |

Dans VS Code, `Ctrl+Maj+P` › **Python: Select Interpreter** › `.venv`.

---

## 🔑 Comptes

| Accès | Identifiants |
|---|---|
| « Qui passe la séance ce soir ? » | 8 profils de démo en **1 clic** sur l'écran d'accueil (Marty, Lucia, Camille, Enzo, Chloé, Henri, Sarah, Lucas) |
| Compte démo (formulaire) | `marty.dubois@example.com` · `retro1985` |
| 180 membres fictifs | adresse visible dans l'admin (`…@example.com`) · mot de passe `retro1985` |
| Vrais comptes | créés via « Créer mon compte » : **e-mail + mot de passe obligatoires** (pas d'accès en 1 clic) |
| Espace admin | code **`007`** (bouton 🔒 Admin) |

> Pour une vraie mise en ligne : copier `.streamlit/secrets.toml.exemple` en `.streamlit/secrets.toml` et remplacer `ADMIN_MDP`. Le code « 007 » n'est qu'une valeur de démonstration.

---

## 🧭 Écrans

| Écran | Contenu |
|---|---|
| **Accueil public** | Bannière DeLorean, « Qui passe la séance ce soir ? » (profils démo), connexion, création de compte |
| **Inscription (5 étapes)** | Identité + consentement RGPD → avatar (24, par catégorie, façon Netflix) → genres (façon Spotify) → décennies, durée, origine, style → 3 coups de cœur minimum |
| **Pour toi** | Bannière « Bon retour à 88 MPH, Prénom Nom » · Sélection 88 MPH avec « Ton flux en ce moment » (goûts compris par le moteur, en %) · Parce que tu as aimé… · Tendances · Coups de cœur de ton jumeau ciné · Tes années · Pépites · Cinéma français · Sagas — cartes avec réactions ❤️ ➕ 🤮 |
| **Explorer** | **Recherche prédictive** (vignette + année dès la 1re lettre, films et personnes) titre FR/VO, acteur ou réalisateur ; filtres genre, période, durée, note, cinéma français ; tri « Pour toi » |
| **88 MPH** | *Tu as aimé… ?* (moteur + graphique de décision) · *Destination année* (**cadran temporel** : on tape une année sur les afficheurs LED rouges puis VALIDER ; bips des touches, buzzer d'erreur, extrait vocal ; la page glisse vers les films de l'année) · **Convecteur temporel** (affiché dès le chargement, sans film, au repos) : humeur → animation façon DeLorean (compteur et jauge 0 → 88 MPH, convecteur temporel détaillé, destination tapée sur les **Time Circuits** rouge/vert/ambre, convecteur qui s'emballe, 0 → 88 MPH, 1,21 gigowatts, onde de choc, flash, traînées de feu ; à l'arrivée PRESENT TIME passe à la date du film) puis **jaquette du film qui se matérialise — cliquable pour ouvrir la fiche** |
| **Fiche film (pleine page)** | Affiche + réactions, synopsis, saga/réalisation/casting, bande-annonce/IMDb/TMDB, **carnet de séance** (date, lieu, note ★, avis), « Pourquoi ce film pour toi ? », films proches, bouton Retour |
| **Mes films** | Carnet de séance (compteurs), Favoris, À voir, Pas pour moi en **lignes compactes** : clic = fiche, 🗑️ = retirer · recherche prédictive limitée à la liste (titre, réalisateur, acteur), filtre (lieu ou genre), **tri** (date, note, titre, année, durée) · 20 lignes puis « Afficher plus » |
| **Profil** | Avatar, niveau & XP, **Mon Rewind**, **jumeaux ciné** (cartes avatar), **9 badges avec progression**, **Mes préférences** (ADN ciné : choix + ce que le moteur utilise en ce moment ; genres et décennies en grille alignée), avatar, infos, **export JSON / suppression (RGPD)** |
| **Admin (007)** | Espace séparé (sans la navigation membre) : vue d'ensemble (KPI + graphiques) · membres (e-mails masqués) · **recette du moteur + réglages en cartes, aperçu avant/après en jaquettes** · **qualité du moteur** (test, exemple concret, simulation « le membre a-t-il la main ? ») · **🖼️ Avatars** · journal & base |
| **📱 Mobile** | Détection automatique + bouton de bascule (cadre téléphone sur ordinateur). Barre de navigation en bas, grilles en 2 colonnes |

---

## 🧠 Le moteur de recommandation

Chaque critère donne une note entre 0 et 1 ; l'admin règle son **poids** (0 à 10). Score = somme des poids × notes, ramenée sur 100.

| Réglage admin (vulgarisé) | Ce qui est calculé |
|---|---|
| 🎭 Même genre | Genre identique (mode film) ou affinité du membre pour le genre (déclarée + aimée) |
| 📅 Même époque · ↔️ écart toléré | Proximité d'année ou affinité par décennie |
| ⏳ Durée similaire | Proximité de durée / format préféré |
| 📖 Histoire qui se ressemble | Similarité des résumés **TF-IDF** (scikit-learn), cosinus |
| 🌟 Acteurs en commun | Acteurs partagés, stars omniprésentes pondérées à la baisse (IDF) |
| 🎬 Même réalisateur | Réalisateurs partagés |
| 👥 Goûts des membres | **Filtrage collaboratif** : membres aux j'aime proches (cosinus) |
| 🧬 Préférences / ❤️ Ce que le membre a aimé | Dosage entre goûts déclarés et comportement réel : j'aime, notes 4-5★ (5★ pèsent 1,5×), séances, « À voir » (signal faible) et « Pas pour moi » (retire du poids au genre rejeté) |
| ⚡ Réactivité aux dernières actions | Les actions récentes pèsent plus : le poids est divisé par 2 toutes les « 40 / réglage » actions (réglage 5 → toutes les 8 actions ; 0 = pas d'effet) |
| 🎯 Respect de toutes ses envies | **Calibrage** (méthode « calibrated recommendations », Netflix) : la sélection reprend les proportions des goûts du membre (ex. 48 % comédie, 32 % action, 21 % SF) au lieu de ne montrer que le genre dominant |
| ⭐ Bonnes notes | Note IMDb pondérée par le nombre de votes |
| 🎟️ Pépites ↔ Succès en salles | Bonus/malus selon les entrées France |
| 🇫🇷 Coup de pouce cinéma français | Bonus aux films (co)produits en France |
| 🌈 Diversité | Re-classement **MMR** |
| 🔗 Saga · 🙈 Déjà vus · 🚫 Note minimale · 🔢 Nombre | Règles d'affichage |

**Preuve que les réglages comptent** : l'onglet *Qualité du moteur* cache 20 % des films aimés de 80 membres et mesure si le moteur les retrouve (taux de réussite, précision, rappel, couverture), comparé à « les plus populaires » et « au hasard », avec un exemple concret en jaquettes. Données fictives → résultats indicatifs.

**Le membre a-t-il la main ?** (onglet *Qualité du moteur*, simulation sans écriture en base) — mesures sur Marty, réglages d'usine :

| Action du membre | Effet sur sa sélection |
|---|---|
| ❤️ 5 films d'horreur aimés | 4 films sur 8 changent · horreur 0 % → 21 % des 24 films proposés |
| 🤮 5 comédies rejetées | comédie 50 % → 29 % |
| 🧬 Genres passés à Horreur + Thriller | 4 films sur 8 changent · horreur 0 % → 25 %, thriller 0 % → 25 % |

Effet sur les **autres** membres : un membre seul ne change pas les recommandations des autres (0 sur 179 dans le test) ; l'effet est **collectif** : 20 membres qui aiment un même film le placent n° 6 des « Tendances », 40 membres → n° 1. Les « Pas pour moi » et les préférences ne touchent que le membre lui-même.

---

## 🗄️ Base de données (`data/fttp.db`, SQLite)

Créée automatiquement au premier lancement : 180 membres fictifs (dont 8 profils démo), ≈ 14 000 interactions, ≈ 1 300 séances, ≈ 9 400 événements.

| Table | Contenu |
|---|---|
| `utilisateurs` | e-mail, prénom, nom, pseudo, **hash du mot de passe**, avatar, tranche d'âge, ville, newsletter, consentement, dates, fictif, `est_demo` |
| `preferences` | genres, décennies, durée, origine, style (inscription, modifiables) |
| `interactions` | like · dislike · liste · vu · note (1-5), source, date |
| `seances` | carnet : film, date de séance, lieu (cinéma / streaming / TV-DVD), note, avis |
| `evenements` | connexions, recherches, fiches ouvertes (et depuis quelle reco), actions admin |
| `parametres` | réglages du moteur enregistrés par l'admin |

---

## 🖼️ Avatars

- 24 avatars dans `static/avatars/` (+ `mini/` pour l'en-tête) décrits dans `static/avatars/avatars.json` (libellé, catégorie, visible).
- **Ajouter des avatars** : Admin › 🖼️ Avatars › déposer une planche 3 × 2 (JPG/PNG) → découpage automatique → nommer → Importer. Libellés, catégories et visibilité se modifient dans le tableau.

---

## 🎨 Style et polices

- Boutons et onglets style **GTA VI × Retour vers le futur** : biseautés, italique majuscule, dégradé « coucher de soleil » pour l'action principale.
- Phrase de la bannière en **Kanit Black Italic** avec le dégradé du logo.
- Polices libres (licence OFL) **intégrées au projet** dans `static/polices/` : Kanit, Plus Jakarta Sans, Orbitron, Share Tech Mono, **DSEG7 / DSEG14** (afficheurs LED à segments des Time Circuits). L'app garde son apparence **même sans internet** (soutenance hors ligne). Licences dans `static/polices/licences/`.

- **Titres « Ligne de fuite »** : logo (`static/logos/`) + titre Kanit italique ivoire + filet orange → fuchsia jusqu'au bord + sous-titre aligné (`interface/mise_en_page.py`, CSS `17_titres_fuite.css`).
- **Animations** (`18_animations_et_cadran.css`) : logo qui glisse, filet qui se trace, cartes en cascade, survol lumineux, fondu de 2 s avec léger glissement vers le haut (16 px), pop de l'emoji ❤️ ➕ 🤮. Tout est coupé si le système demande de réduire les animations.

## 🔊 Sons

Interrupteur **« Son »** dans le bandeau (actif par défaut). Fichiers dans `static/sons/` :

| Quand | Son |
|---|---|
| Premier clic ou première touche de la page | `FFTP_Theme.mp3` (les navigateurs interdisent l'audio avant un premier geste) |
| ❤️ ajouté · ❤️ retiré · 🤮 ajouté | `pizza.mp3` · `Non_Salauds.mp3` · `pas_le_pied.mp3` |
| « Lancer le convecteur temporel » | `Bon-voyage-Attention-a-la-tete.mp3` |
| Cadran temporel | bips des touches, buzzer d'erreur, un des 4 extraits vocaux au VALIDER |

Code : `interface/sons.py` et `interface/cadran.html`. Ce sont des fichiers fournis par le porteur du projet : vérifier les droits avant toute diffusion publique.

## 🔎 Recherche prédictive

Composant maison sans dépendance (`composants/recherche/index.html`) : au premier lancement, le catalogue est exporté dans `static/recherche_<empreinte>.json` (≈ 1 Mo, recréé automatiquement si le CSV change) ; le navigateur filtre ensuite à chaque lettre, sans recharger la page. Flèches ↑ ↓ pour naviguer, Entrée pour choisir, Échap pour fermer. Utilisé dans Explorer, 88 MPH (« Tu as aimé… ? »), Mes films et l'aperçu admin.

## 🔐 Sécurité & RGPD

- Mots de passe : **PBKDF2-SHA256, 600 000 itérations, sel unique** ; temps de réponse identique si l'e-mail n'existe pas.
- Anti-force brute : blocage 30 s après 5 échecs (membres) et 60 s (admin) ; tentatives admin journalisées.
- Connexion en 1 clic **réservée aux 8 profils de démo** (`est_demo = 1`).
- Consentement explicite, inscription dès 15 ans ; **export JSON** (carnet inclus) et **suppression du compte** depuis le profil.
- Admin : e-mails masqués par défaut, export/suppression d'un membre, journal des actions.
- Adresses fictives en `@example.com` ; `.gitignore` exclut `.venv`, `secrets.toml` et la base des membres.

---

## 📁 Structure

```
Forward_To_The_Past/
├── app.py                  # point d'entrée : thème, en-tête, navigation, routage
├── config/                 # réglages et libellés (moteur, catalogue, affichage, base, avatars, chemins) — aucun calcul
├── outils/                 # petites fonctions pures : texte (normaliser, format_entrees), calcul
├── donnees/                # SQLite par sujet (base, securite, membres, interactions, carnet, journal, reglages) + catalogue CSV
├── medias/                 # avatars (galerie, import de planches) et affiches (locales ou TMDB)
├── demo/                   # membres fictifs + 8 profils démo (CLI : python -m demo.generation) — retirable
├── moteur/                 # communauté, profil membre, recommandation (film→films, membre→films), sélection, explications, évaluation
├── etat/                   # cache, contexte de la page, actions des boutons, navigation, XP & badges
├── interface/              # thème (style/*.css + theme.py) et composants : cartes, tuiles, jaquettes, barres, Time Circuits, graphes,
│                           #   titres « Ligne de fuite » (mise_en_page, logos_titres), retour en haut (defilement), cadran temporel (cadran.py + cadran.html), sons
├── recherche/              # recherche prédictive : composant (__init__.py) + index JSON (index.py)
├── composants/recherche/   # composant HTML/JS de la recherche prédictive
├── vues/                   # un fichier par écran : auth, accueil, explorer, machine, fiche, mes_films, profil
│   └── admin/              # espace admin : un fichier par onglet (+ connexion, chargement, comparaison, simulation)
├── data/                   # Catalogue_CNC_VF.csv + vecteurs_voyage4large.npz / .json (critère « Histoire ») + fttp.db (créée au lancement)
├── static/                 # logo, bannière, avatars/ (+ mini/, avatars.json), 39 affiches locales, affiche_introuvable.png,
│                           #   logos/ (27 pictogrammes des titres), sons/ (8 MP3 : thème, réactions, cadran), polices/
├── .streamlit/             # config.toml (thème, fichiers statiques) + secrets.toml.exemple
├── .vscode/settings.json   # interpréteur .venv
├── LISEZMOI_CODE.md        # comprendre et modifier le code : « je veux modifier… → fichier », glossaire, règles
├── controle_correspondance.json  # où se trouve chaque élément de la V9 (utilisé par le kit de contrôle)
├── controle_fttp/          # kit de contrôle de non-régression (voir controle_fttp/LISEZMOI.md)
├── controle_v13/           # contrôles du moteur, des vecteurs Large et du repli TF-IDF
└── requirements.txt        # librairies (Streamlit 1.50, pandas, scikit-learn, plotly, Pillow…)
```

> **Pour modifier le code** : commencer par `LISEZMOI_CODE.md` (schéma d'ensemble en section 3).
> **Pour changer l'apparence** (couleur, police, taille, alignement, contour…) : `LISEZMOI_CODE.md` section 5 et `interface/style/*.css`.

## 🛠️ Dépannage

| Symptôme | Solution |
|---|---|
| « Affiche introuvable » partout | Pas d'accès à `image.tmdb.org` : les 39 affiches locales restent affichées, les autres montrent `static/affiche_introuvable.png` (aussi utilisée pour les 5 films sans jaquette) |
| Ancienne affiche ou ancien comportement après une mise à jour sur Streamlit Cloud | Le serveur garde des modules en mémoire : *Manage app* › ⋮ › **Reboot app** |
| Polices absentes | Vérifier que le dossier `static/polices/` est présent (polices servies localement) |
| Pas de son au démarrage | Normal tant qu'on n'a pas cliqué sur la page (règle des navigateurs) ; vérifier l'interrupteur « Son » et `static/sons/` |
| Un style ou le cadran ne change pas après modification | Arrêter puis relancer l'app : les `.css` et `interface/cadran.html` sont lus au démarrage |
| Catalogue introuvable | Placer `Catalogue_CNC_VF.csv` dans `data/` |
| Erreur après mise à jour | Supprimer `data/fttp.db` puis relancer (la base est recréée) |

## 📚 Sources des données et usage

- **Catalogue** (`data/Catalogue_CNC_VF.csv`) construit à partir de :
  - **IMDb Non-Commercial Datasets** (titres, notes, votes, casting, réalisation) — https://developer.imdb.com/non-commercial-datasets/ — information courtesy of IMDb (https://www.imdb.com), usage personnel et non commercial ;
  - **TMDB** (affiches, synopsis, langues, pays, équipe technique, plateformes) — *This product uses the TMDB API but is not endorsed or certified by TMDB* — https://www.themoviedb.org ;
  - **Wikidata** (identifiants, sagas, prix et nominations) — données CC0 — https://www.wikidata.org ;
  - **registre des visas d'exploitation du CNC** (data.gouv.fr) pour relier les films au CNC ;
  - entrées en salles en France issues des données publiques du CNC.
- **Usage pédagogique et non commercial** : projet du bootcamp Data Analyst (ciné-club « Forward To The Past », appel à projets CNC). Aucune exploitation commerciale du catalogue ni de l'app.
- **Membres** : la base `data/fttp.db` n'est pas publiée (`.gitignore`) ; elle est recréée au lancement avec des membres de démonstration fictifs.
- **Code admin de démonstration** : « 007 » tant que `.streamlit/secrets.toml` n'existe pas. Avant toute mise en ligne, créer ce fichier avec `ADMIN_MDP = "…"`.

## ✅ Contrôle de non-régression

Le dossier `controle_fttp/` contient le kit qui prouve qu'une version modifiée calcule et affiche exactement la même chose que la référence. Le copier à côté du projet, puis suivre `controle_fttp/LISEZMOI.md`.

---

## 📝 Historique des versions

### V13 (03/12/2026)

La base est la V12.1 du dossier de référence, avec ses corrections mobiles V12.1.1. Les vecteurs Large remplacent Nano pour le critère Histoire. Le texte de chaque film regroupe les synopsis français et source et les mots-clés. Le catalogue garde ses 53 colonnes. Les pondérations et les règles de classement proviennent de la V12.1.

Les fichiers `data/vecteurs_voyage4large.npz` et `data/vecteurs_voyage4large.json` sont inclus. Le manifeste identifie le modèle, le corpus et les empreintes des fichiers. Voyage communique un alias de modèle pour cet export API. Le SHA-256 de la matrice livrée figure dans le manifeste.

Dans **Admin → Qualité**, la ligne « Critère Histoire » indique le modèle effectivement chargé. Le contrôle livré s'exécute depuis le dossier de l'application avec `python -m unittest discover -s controle_v13 -p test_livraison.py -v`. La suite étendue se lance avec `python -m pytest controle_v13 -q`.

### V12.1 (02/12/2026)

**Résultat :** V12.1 = V12 (moteur inchangé : vecteurs Voyage-4-nano, poids, MMR, règle saga) + une refonte de **l'interface** :
retour en haut sans saut, titres « Ligne de fuite » avec logos, animations, **cadran temporel** pour choisir l'année de destination,
convecteur affiché dès le chargement, et **sons**. Aucun changement du moteur, des scores, du catalogue, des données membres ni des requêtes.

#### 1. Ce qui change
| Partie | Changement | Fichiers |
|---|---|---|
| **Retour en haut** | La page remonte à chaque changement d'écran (page, fiche, retour), sans saut ni dérive. Un clic ❤️ ou un filtre ne remonte pas. Un élément est toujours émis (sinon le rerun suivant décalait l'arbre et recréait onglets et cadran). | `interface/defilement.py` (nouveau), `etat/navigation.py`, `app.py` |
| **Titres « Ligne de fuite »** | Logo + titre Kanit italique ivoire + filet orange → fuchsia jusqu'au bord + sous-titre aligné. Titre trop long : le filet passe dessous. 27 logos locaux. Seul l'emoji remplacé par un logo est supprimé. | `interface/mise_en_page.py` (`titre_page`, `titre_fuite_html`, `section(logo=…)`), `interface/logos_titres.py`, `interface/style/17_titres_fuite.css`, `mobile.css`, `static/logos/`, `vues/*` |
| **Animations** | Logo qui glisse, filet qui se trace, cartes en cascade, survol lumineux, fondu de 2 s avec léger glissement vers le haut (16 px), pop de l'emoji ❤️ ➕ 🤮 (sans carré). Tout coupé avec `prefers-reduced-motion`. | `interface/style/18_animations_et_cadran.css` |
| **Cadran temporel** | Dans 88 MPH › Destination année : afficheurs LED rouge/vert, touches DTMF, buzzer d'erreur, séquence de verrouillage. Remplace les cartes d'années et le curseur. Années du catalogue (1960–2016). Après VALIDER : glissement lent vers « Tes films de… ». | `interface/cadran.py`, `interface/cadran.html`, `vues/machine.py` |
| **Convecteur au repos** | Tout le bloc s'affiche dès le chargement, sans film (0 MPH, convecteur, Time Circuits, billet « ? »). Le lancement fonctionne comme avant. | `vues/machine.py`, `18_animations_et_cadran.css` |
| **Sons** | Thème `FFTP_Theme.mp3` au premier clic ; ❤️ ajouté → `pizza.mp3` ; ❤️ retiré → `Non_Salauds.mp3` ; 🤮 → `pas_le_pied.mp3` ; lancement du convecteur → `Bon-voyage-Attention-a-la-tete.mp3` ; cadran : bips DTMF, buzzer, 4 extraits vocaux. Interrupteur « Son » dans le bandeau. | `interface/sons.py`, `static/sons/`, `app.py` |

Détail ligne par ligne (ajoutées / supprimées) : `SAVE/kit_complet_FTTP_V12/CHANGEMENTS.md`.

#### 2. Ce qui ne change pas
Moteur (`moteur/`), catalogue et vecteurs (`data/`), base (`donnees/`), scores, réactions, ordre et nombre des écrans, libellés dynamiques, états de session.

#### 3. Contrôles réalisés (Streamlit 1.50, navigateur intégré)
- Filets jusqu'au bord sur Pour toi, Explorer, Mes films, Profil, 88 MPH, fiche.
- Pop mesuré : emoji ×2,68, bouton inchangé, aucun contour, aucun fond.
- Cadran 760 px sans rectangle de fond ; validation → films de l'année, toast, onglet conservé, cadran non recréé.
- Convecteur : état au repos puis lancement (film, bouton « Ouvrir la fiche », résultats).
- Sons : déclenchements comptés dans le navigateur (réactions, navigation, cadran) ; thème en lecture au premier vrai clic.
- Tests `controle_v12` : 11 réussis, 1 ignoré. Syntaxe de tous les `.py` contrôlée.

#### 4. Limites connues
- **Sons non écoutés** : seul leur déclenchement est vérifié. Volumes et qualité à régler à l'oreille (`interface/sons.py`).
- **Le thème ne peut jouer qu'après un premier geste** (règle des navigateurs).
- **Droits** : le thème et les extraits (film, musique) sont des fichiers fournis par le porteur du projet : vérifier les droits avant toute diffusion publique ou mise en ligne.
- Sur « Pour toi » et « Explorer », un film aimé disparaît de la liste (« masquer les vus ») : le pop s'y voit à peine ; il est visible sur la fiche.
- Le **kit `controle_fttp`** (golden master) signalera les zones CSS 17 et 18 (attendu, non régénéré).
- **`GUIDE_PERSONNALISATION.html`, `architecture.html`, `preuves/`, `NOTE_V12.md`, `NOTE_V12_1.md`, `LISEZ_D_ABORD.md` et `BUGS_ET_RISQUES.md` sont supprimés** (décision du 02/12/2026 ; leur contenu utile est repris ici) : leurs `fichier:ligne` n'étaient plus à jour. Ils restent dans `Forward_To_The_Past_V12.zip`. Le schéma d'ensemble est dans `LISEZMOI_CODE.md` (section 3), « où modifier quoi » en section 5.
- Mobile iOS non testé ; fluidité du fondu, de la cascade et du glissement non jugée à l'œil.
- Non faits : squelettes de chargement, effet du convecteur au lancement, confettis de badge.

#### 5. Lancer
```powershell
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m streamlit run app.py
```
Placer `vecteurs_voyage4nano.npz` et `.json` dans `data/` (sinon retour au TF-IDF de la V10.5, voir « V12 » plus bas). La base de démo se crée au premier lancement (environ 15 s).

#### 6. Retour arrière
Réextraire `Forward_To_The_Past_V12.zip` (V12 d'origine). Le moteur étant inchangé, les recommandations sont identiques.

#### 7. Mise en ligne
**Publiée le 02/12/2026** : branche `V12.1`, pull request n°7 vers `main` (elle inclut la V12). Après la fusion : *Manage app* › ⋮ › **Reboot app** sur Streamlit Cloud. Les 8 MP3 (`static/sons/`, ≈ 0,7 Mo) et les 27 logos (`static/logos/`) sont dans le dépôt : **le dépôt étant public, les sons sont téléchargeables** (droits à vérifier).

#### Corrigé en cours de route (V12.1)
| Constat | Cause | Correction |
|---|---|---|
| Après une navigation, onglets et cadran recréés (retour à l'onglet 1) | le composant de retour en haut n'était émis qu'une fois : tout ce qui est dessous se décalait d'un rang | `interface/defilement.py` émet toujours un élément |
| Le « pop » des réactions ne se voyait pas | le thème force `transform:none!important` sur ces boutons | animation sur `scale`/`rotate` de l'emoji |
| Rectangle noir derrière le cadran | `color-scheme: dark` dans la page de l'iframe la rend opaque | propriété retirée de `interface/cadran.html` |
| Carré autour de l'emoji actif et au survol | fond d'origine du thème | fond transparent forcé pour les réactions |
| **Mobile** : pseudo du membre écrit à la verticale dans le bandeau, grand vide sous le bandeau | l'interrupteur « Son » ne laissait plus de place | sur mobile : membre = avatar seul, « ? » masqués, une ligne (Admin en cadenas sous 385 px) ; marge haute pour la barre Streamlit Cloud |
| **Mobile** : genre coupé (« Comé… ») sur les cartes, « Comédie drama… » dans le Profil | cartes étroites | réactions ❤️ ➕ 🤮 sous l'année et le genre ; libellés sur deux lignes |
| Vide sous le cadran temporel (ou chevauchement) | le conteneur Streamlit gardait 380 px | il suit la hauteur calculée par `cadran.html` |
| La barre du bas et le bandeau glissaient pendant le fondu | fondu appliqué à tous les éléments | bandeau et barre exclus du fondu (mobile) |
| La barre de recherche « sautait » à l'ouverture d'une page | l'iframe démarrait à 2 px puis passait à 46 px | `iframe.stCustomComponentV1{min-height:46px}` |
| Ancien son entendu après remplacement d'un MP3 | Streamlit sert `static/` avec un cache de 10 ans | adresses des sons suffixées `?v=<date>` (`interface/sons.py`, `version_sons`) |

#### Limites supplémentaires (V12.1)
- **Le cadran renvoie l'année à Streamlit par un champ caché** (`.st-key-dest_pont input`, touches simulées) : un changement de Streamlit peut casser la validation (vérifié sous 1.50). Solution durable : un composant Streamlit bidirectionnel.
- **La toute première validation d'une session peut recréer le cadran** (bref scintillement) : il se réaffiche grâce à la mémoire de la dernière destination.
- **Pages longues (« Pour toi »)** : les rubriques apparaissent au fur et à mesure du calcul et poussent le contenu dessous ; le fondu l'adoucit sans le supprimer. Solution : réserver la hauteur des grilles.
- **Droits des sons** : voir plus haut ; à régler avant toute mise en ligne publique.

### V12 (01/12/2026)

**Résultat :** V12 = code V10.5 (commit `961bffc`) + critère « 📖 Histoire » calculé avec les vecteurs Voyage-4-nano `bilingue_mots_cles` en 2 048 dimensions. Le reste du moteur ne change pas (poids, MMR, règle saga, « Pour toi »).

#### 1. Sources utilisées (et rien d'autre)
| Source | Rôle | Contrôle |
|---|---|---|
| `FTTP_M0_V10_5/Forward_To_The_Past_V10.5` | Code de départ | Identique au dépôt GitHub, commit `961bffc` |
| `data/Catalogue_CNC_VF.csv` | Catalogue (inchangé) | SHA-256 `27d81337…2555f` |
| `bilingue_mots_cles__2048/vecteurs_voyage4nano.npz` + `.json` | Vecteurs des 7 356 films | Manifeste : modèle, révision, texte, dimension, SHA du catalogue, SHA des vecteurs (`cfd64b82…3645`) |

Texte vectorisé (fait vérifié : empreinte recalculée sur le catalogue = `17ff08f9…13f2`, identique au manifeste) :
`Synopsis FR : <overview_fr>` · `Synopsis source : <overview>` · `Mots-clés : <mots_cles>`.

#### 2. Ce qui change dans le code
| Fichier | Changement |
|---|---|
| `donnees/vecteurs.py` (nouveau) | Lit le `.npz` et le `.json`, vérifie le manifeste, aligne les vecteurs sur les tconst, recentre (vecteur moyen retiré) puis norme. Au moindre écart → `None` + motif. |
| `donnees/catalogue.py` | `ressemblance(lignes, colonnes)` unique pour tout le moteur : cosinus des vecteurs (négatifs → 0) ; repli TF-IDF V10.5 si vecteurs absents ou non conformes. Mots-clés TMDB chargés pour les explications. |
| `config/catalogue.py` | Noms des fichiers, identité exigée des vecteurs, échelle de référence TF-IDF (`ECHELLE_TFIDF = 0,1660`), `mots_cles` obligatoire. |
| `moteur/recommandation.py`, `moteur/selection.py` | Utilisent `cat.ressemblance` ; pénalité des rejets (0,6) et diversité (1,5) multipliées par `cat.echelle`. |
| `outils/calcul.py` | `echelle_ressemblance` : 99e centile des ressemblances film ↔ 200 plus proches voisins (300 films, graine 2026). |
| `etat/cache.py` | Le catalogue est relu si le CSV **ou** le manifeste des vecteurs change. |
| `moteur/explications.py` | « 📖 Histoire proche (mots-clés communs les plus rares) » en V12. |
| `vues/admin/onglet_qualite.py` | Affiche le calcul utilisé pour « Histoire » ; alerte orange en cas de repli TF-IDF. |
| `config/reglages_moteur.py` | Texte du curseur « Histoire » mis à jour. |
| `controle_v12/` (nouveau) | Tests pytest (maquette, repli, alignement, égalité avec la V10.5). |

**Pourquoi `cat.echelle` :** la valeur brute d'un cosinus de vecteurs n'a pas la même taille qu'un cosinus TF-IDF. Le critère « Histoire » lui-même est ramené entre 0 et 1 (insensible à l'échelle). En revanche la diversité et la pénalité des rejets utilisent la valeur brute : `echelle = 0,1660 / (même mesure sur les vecteurs)`, calculée au chargement, garde leur force V10.5. *Hypothèse :* l'égalisation au 99e centile est un choix raisonnable, non validé par des notes humaines.

#### 3. Contrôles réalisés (faits vérifiés, sandbox Claude, Python 3.13, Streamlit 1.50)
| Contrôle | Résultat |
|---|---|
| `pytest controle_v12` (maquette au format exact du fichier réel) | 11 réussis, 1 ignoré (vrais vecteurs absents du bac à sable) |
| Sans vecteurs : V12 vs V10.5 sur 400 listes « Tu as aimé X ? » | **Identiques** |
| Kit `controle_fttp` (golden master) V10.5 vs V12 sans vecteurs | 4 écarts, **tous voulus** (colonne `mots_cles`, texte du curseur) ; 112 « Pour toi », 105 « films proches », explications, évaluation, scénario base : identiques |
| Kit `controle_fttp` V12 avec maquette | Tous les calculs passent, aucun plantage (écarts attendus) |
| Démarrage Streamlit (AppTest + serveur) avec maquette | OK, 0 exception |
| Chargement / latence (maquette 30,4 Mo) | ≈ 0,9 s au démarrage ; ≈ 8 ms par « Tu as aimé X ? » |

**Non testé ici :** les vrais vecteurs (30 Mo, au-delà de la limite du connecteur Drive) et les captures visuelles (Chromium). À faire chez toi : section 4.

#### 4. Lancer et vérifier chez toi
1. Dézipper `Forward_To_The_Past_V12.zip`.
2. Copier `vecteurs_voyage4nano.npz` et `vecteurs_voyage4nano.json` (dossier V12 du Drive) dans `data/`.
3. Terminal VS Code dans le dossier :
```powershell
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt pytest
python -m pytest controle_v12 -q          # attendu : 11 réussis, 1 ignoré (comparaison V10.5 : voir ci-dessous)
$env:FTTP_V10_5="C:\chemin\vers\Forward_To_The_Past_V10.5" ; python -m pytest controle_v12 -q   # 12 réussis
python -m streamlit run app.py
```
4. Admin › 🧪 Qualité : la ligne « 📖 Critère Histoire : Voyage-4-nano · bilingue_mots_cles · 2048 dimensions · 7356 films » doit s'afficher (sinon : alerte orange avec le motif).

#### 5. Retour arrière
Supprimer les deux fichiers de `data/` → l'app recommande exactement comme la V10.5 (prouvé ci-dessus). Ou redéployer la V10.5 (commit `961bffc`).

#### 6. Mise en ligne
**Publiée avec la V12.1** (pull request n°7, 02/12/2026) : les deux fichiers de vecteurs sont dans `data/` du dépôt (30 Mo : sous la limite GitHub de 100 Mo). À faire : citer le modèle Voyage-4-nano (licence à vérifier sur sa page Hugging Face).
