"""Gestion des URL des affiches de films."""
from __future__ import annotations

import re

from config.chemins import URL_AFFICHE_INTROUVABLE, URL_TMDB_IMAGES

# Adresse web de l'affiche de remplacement (relative, comme les autres fichiers de static/)
URL_INTROUVABLE = URL_AFFICHE_INTROUVABLE
CHEMIN_TMDB_VALIDE = re.compile(r"/[A-Za-z0-9_-]+\.(?:jpg|jpeg|png)")  # forme d'un poster_path TMDB


def url_affiche(chemin: str, taille: str = "w342") -> str:
    """Renvoie l'URL de l'affiche TMDB ou de l'image de remplacement si le chemin est invalide."""
    chemin = chemin.strip()
    if not CHEMIN_TMDB_VALIDE.fullmatch(chemin):
        return URL_INTROUVABLE

    return URL_TMDB_IMAGES + taille + chemin
