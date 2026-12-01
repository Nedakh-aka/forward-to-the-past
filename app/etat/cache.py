"""Gestion du cache du catalogue et des données communautaires."""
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
        return _catalogue(hashlib.sha256(contenu).hexdigest(), contenu)
    except FileNotFoundError as e:
        st.error(str(e))
        return None
    except (OSError, UnicodeError, ValueError) as e:
        st.error(f"Impossible d'ouvrir le catalogue : {e}")
        return None


@st.cache_resource(max_entries=3, show_spinner=False)
def _communaute(_cat: Catalogue, version: str) -> Communaute:
    """Charge la communauté en mémoire avec une clé de cache liée aux interactions."""
    return Communaute(_cat, interactions.toutes_interactions())


def communaute(cat) -> Communaute:
    """Données communautaires à jour (recalculées seulement si les interactions ont changé)."""
    return _communaute(cat, interactions.version_communaute())


def parametres() -> dict:
    """Réglages actuels du moteur."""
    return reglages.lire_parametres(PARAMS_DEFAUT)
