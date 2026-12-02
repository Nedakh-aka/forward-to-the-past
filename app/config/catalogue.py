"""Configuration du catalogue de films."""

# Colonnes obligatoires du catalogue
COLONNES_REQUISES = (
    "tconst",
    "tmdb_id",
    "titre_affiche",
    "originalTitle",
    "startYear",
    "runtimeMinutes",
    "genre_source",
    "original_language",
    "origine_production",
    "production_countries",
    "film_francais",
    "entrees_france",
    "type_cumul_entrees",
    "saga",
    "averageRating",
    "numVotes",
    "overview",
    "poster_path",
    "acteurs_principaux",
    "acteurs_nconst",
    "realisateurs",
    "realisateurs_nconst",
    "overview_fr",
    "source_fr",
)

# Langues originales et origines de production : codes du CSV → libellés affichés sur la fiche film
LANGUES = {
    "en": "Anglais",
    "fr": "Français",
    "it": "Italien",
    "de": "Allemand",
    "es": "Espagnol",
    "ja": "Japonais",
    "zh": "Chinois",
    "cn": "Cantonais",
    "ru": "Russe",
    "sv": "Suédois",
    "ar": "Arabe",
    "fa": "Persan",
    "pl": "Polonais",
    "da": "Danois",
    "ko": "Coréen",
    "pt": "Portugais",
    "el": "Grec",
    "nl": "Néerlandais",
    "tr": "Turc",
    "hi": "Hindi",
    "he": "Hébreu",
    "hu": "Hongrois",
}
ORIGINES_PRODUCTION = {
    "Prod_100%_France": "100 % française",
    "Co_production_Française": "Coproduction française",
    "Étrangère": "Étrangère",
    "Origine inconnue": "Origine inconnue",
}

# Période couverte par le catalogue (curseurs « Période » et « année de destination », bannière d'accueil)
ANNEE_MIN = 1960
ANNEE_MAX = 2016