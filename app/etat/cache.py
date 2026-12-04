"""Gestion du cache du catalogue et des données communautaires.

Le catalogue est considéré comme immuable pendant l'exécution
de l'application.
"""
from __future__ import annotations

import hashlib

import streamlit as st

from config.chemins import CHEMIN_CATALOGUE
from config.reglages_moteur import PARAMS_DEFAUT
from donnees import interactions, reglages
from donnees.catalogue import Catalogue, lire_catalogue
from moteur.communaute import Communaute


@st.cache_resource(max_entries=2, show_spinner="Allumage du moteur… 88 % … 100 % ⚡")
def _catalogue(empreinte: str, _contenu: bytes) -> Catalogue:
    """Version mise en cache : relue seulement si l'empreinte du fichier CSV change."""
    return lire_catalogue(_contenu)


def catalogue() -> Catalogue | None:
    """Charge le catalogue avec mise en cache, ou retourne None en cas d'erreur."""
    try:
        contenu = CHEMIN_CATALOGUE.read_bytes()
        empreinte = hashlib.sha256(contenu).hexdigest()

        return _catalogue(empreinte, contenu)

    except FileNotFoundError as erreur:
        st.error(str(erreur))
        return None

    except (OSError, ValueError) as erreur:
        st.error(f"Impossible d'ouvrir le catalogue : {erreur}")
        return None


@st.cache_resource(max_entries=3, show_spinner=False)
def _communaute(
    _catalogue: Catalogue,
    version_interactions: str,
) -> Communaute:
    """Charge la communauté en mémoire avec une clé de cache liée aux interactions."""
    return Communaute(_catalogue, interactions.toutes_interactions())


def communaute(catalogue: Catalogue) -> Communaute:
    """Retourne la communauté selon la version des interactions."""
    return _communaute(catalogue, interactions.version_communaute())


def parametres() -> dict:
    """Réglages actuels du moteur."""
    return reglages.lire_parametres(PARAMS_DEFAUT)
