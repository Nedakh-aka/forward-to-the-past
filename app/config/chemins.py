"""Configuration des chemins et des URL de l'application."""

from pathlib import Path


# Répertoires
RACINE_PROJET = Path(__file__).resolve().parents[2]
RACINE_APP = RACINE_PROJET / "app"
DOSSIER_STATIC = RACINE_APP / "static"
DOSSIER_AVATARS = DOSSIER_STATIC / "avatars"
DOSSIER_COMPOSANT_RECHERCHE = RACINE_APP / "composants" / "recherche"

# Fichiers de données
CHEMIN_CATALOGUE = RACINE_PROJET / "data" / "processed" / "catalogue_enrichi.csv"
BDD_PAR_DEFAUT = RACINE_APP / "data" / "fttp.db"  # Surcharge possible via FTTP_BDD

# URL des ressources
URL_STATIQUE = "app/static/"
URL_TMDB_IMAGES = "https://image.tmdb.org/t/p/"
URL_AFFICHE_INTROUVABLE = URL_STATIQUE + "affiches/affiche_introuvable.png"
