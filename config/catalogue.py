"""Paramètres du catalogue de films (fichier CSV) : nom, emplacements possibles, colonnes obligatoires, libellés.

Utilise     : —
Utilisé par : demo (generation), donnees (catalogue), etat (cache), interface (textes),
              vues (auth, explorer, fiche, machine)
"""
from pathlib import Path

# Nom du fichier catalogue, cherché dans data/ puis dans le Drive (voir chemin_csv)
CSV_NOM = "Catalogue_CNC_VF.csv"
DOSSIER_PROJET = Path("Formation Data Analyst", "Projets", "Convaincre le CNC de financer votre projet")
DANS_PROJET = Path("Données", "Finalisées", "catalogue_Final_enrichi", CSV_NOM)
REQUIS = ("tconst", "titre_affiche", "originalTitle", "startYear", "runtimeMinutes", "genre_source",
          "original_language", "origine_production", "film_francais", "entrees_france", "saga",
          "averageRating", "numVotes", "overview", "poster_path", "acteurs_principaux", "acteurs_nconst",
          "realisateurs", "realisateurs_nconst", "mots_cles")

# V13 — Vecteurs des synopsis (modèle Voyage-4-large), calculés HORS de l'app et rangés dans data/.
# L'app ne charge jamais le modèle : elle lit une matrice films × 2048 et fait des produits scalaires.
# Si les fichiers manquent ou ne correspondent pas au catalogue, l'app repasse sur le TF-IDF de la V10.5.
VECTEURS_NOM = "vecteurs_voyage4large.npz"      # tconst + matrice float16 (films × dimension)
MANIFESTE_NOM = "vecteurs_voyage4large.json"    # carte d'identité : modèle, révision, texte, empreintes
VECTEURS_ATTENDUS = {                          # valeurs exigées dans le manifeste
    "modele": "voyage-4-large",
    "revision": "alias API, révision des poids non exposée",
    "input_type": "document",
    "sha256_corpus": "17ff08f9d5ef29c015fbf47e7f5b70949a848e427b915a2084010022486213f2",
    "texte": "bilingue_mots_cles",             # synopsis FR + synopsis source + mots-clés TMDB
    "dimension": 2048,
}
# Échelle de référence du TF-IDF V10.5 sur Catalogue_CNC_VF.csv (SHA 27d81337…) : 99e centile des ressemblances
# entre un film et ses 200 plus proches voisins (300 films, graine 2026 ; outils.calcul.echelle_ressemblance).
# Mesurée le 01/12/2026 sur le code V10.5. Le rapport avec la même mesure sur les vecteurs, calculée au
# chargement, garde à la diversité (MMR) et à la pénalité des rejets la même force qu'en V10.5.
ECHELLE_TFIDF = 0.1660

# Langues originales et origines de production : codes du CSV → libellés affichés sur la fiche film
LANGUES = {"en": "Anglais", "fr": "Français", "it": "Italien", "de": "Allemand", "es": "Espagnol", "ja": "Japonais",
           "zh": "Chinois", "cn": "Cantonais", "ru": "Russe", "sv": "Suédois", "ar": "Arabe", "fa": "Persan",
           "pl": "Polonais", "da": "Danois", "ko": "Coréen", "pt": "Portugais", "el": "Grec", "nl": "Néerlandais",
           "tr": "Turc", "hi": "Hindi", "he": "Hébreu", "hu": "Hongrois"}
ORIGINES_PRODUCTION = {"Prod_100%_France": "100 % française", "Co_production_Française": "Coproduction française",
                       "Étrangère": "Étrangère", "Origine inconnue": "Origine inconnue"}

# Période couverte par le catalogue (curseurs « Période » et « année de destination », bannière d'accueil)
ANNEE_MIN, ANNEE_MAX = 1960, 2016
