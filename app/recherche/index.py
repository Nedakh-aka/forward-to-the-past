"""Construction et mise en cache de l'index de recherche prédictive."""
from __future__ import annotations

import hashlib
import json
from collections import Counter

import streamlit as st

from config.chemins import DOSSIER_STATIC
from donnees.catalogue import Catalogue
from medias.affiches import CHEMIN_TMDB_VALIDE


# Configuration de l'index de recherche.
VERSION_INDEX = "5" # à changer pour forcer la régénération de l'index
LONGUEUR_EMPREINTE = 10
NOMBRE_MIN_OCCURRENCES = 3


def _indexer_films(catalogue: Catalogue) -> list[list]:
    """Construit l'index des films par ordre décroissant de popularité."""
    films = []

    for position in catalogue.par_popularite:
        film = catalogue.df.iloc[int(position)]

        affiche = film["affiche"].strip()

        # Le composant utilise une affiche de remplacement si nécessaire.
        if not CHEMIN_TMDB_VALIDE.fullmatch(affiche):
            affiche = ""

        titre_original = (
            film["original"]
            if film["original"] != film["titre"]
            else ""
        )

        films.append([
            film["tconst"],
            film["titre"],
            titre_original,
            int(film["annee"]),
            film["genre"],
            affiche,
            ", ".join(film["real_noms"][:1]),
        ])

    return films


def _indexer_personnes(catalogue: Catalogue) -> list[list]:
    """Construit l'index des personnes par nombre décroissant d'occurrences."""
    realisateurs = Counter(
        nconst
        for distribution in catalogue.real
        for nconst in distribution
    )
    acteurs = Counter(
        nconst
        for distribution in catalogue.acteurs
        for nconst in distribution
    )

    occurrences = realisateurs + acteurs
    personnes = []

    for nconst, nombre_occurrences in occurrences.most_common():
        if nombre_occurrences < NOMBRE_MIN_OCCURRENCES:
            continue

        if nconst not in catalogue.noms:
            continue

        role = "r" if realisateurs[nconst] >= acteurs[nconst] else "a"

        personnes.append([
            catalogue.noms[nconst],
            nombre_occurrences,
            role,
        ])

    return personnes


@st.cache_resource(show_spinner=False, max_entries=2)
def _index(_catalogue: Catalogue, empreinte: str) -> str:
    """Crée le fichier d'index si nécessaire et retourne son nom."""
    nom_fichier = f"recherche_{empreinte}.json"
    chemin = DOSSIER_STATIC / nom_fichier

    if chemin.exists():
        return nom_fichier

    for ancien_index in DOSSIER_STATIC.glob("recherche_*.json"):
        ancien_index.unlink(missing_ok=True)

    index = {
        "films": _indexer_films(_catalogue),
        "personnes": _indexer_personnes(_catalogue),
    }

    chemin.write_text(
        json.dumps(
            index,
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )

    return nom_fichier


def fichier_index(catalogue: Catalogue) -> str:
    """Identifie l'index à partir des identifiants IMDb et de sa version."""
    contenu = "|".join(catalogue.df.tconst) + VERSION_INDEX
    empreinte = hashlib.sha1(contenu.encode()).hexdigest()[:LONGUEUR_EMPREINTE]

    return _index(catalogue, empreinte)
