"""Classement final d'une recommandation : pertinence, diversité (méthode MMR : pas 10 films quasi identiques),
calibrage sur les proportions de goûts du membre, et règle « un autre volet de la saga ».

Utilise     : donnees (catalogue)
Utilisé par : moteur (recommandation)
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

import numpy as np

from config.reglages_moteur import (
    NOMBRE_MIN_CANDIDATS,
    MULTIPLICATEUR_CANDIDATS,
    NOMBRE_CANDIDATS_PAR_GENRE,
    POIDS_REDONDANCE_GENRE,
    POIDS_REDONDANCE_HISTOIRE,
    POIDS_REDONDANCE_SAGA,
    COEFFICIENT_DIVERSITE,
    COEFFICIENT_CALIBRAGE,
)
from donnees.catalogue import Catalogue



def _ressemblance_entre(
    catalogue: Catalogue,
    candidats: np.ndarray,
    position: int,
) -> np.ndarray:
    """Calcule la ressemblance entre un film sélectionné
    et chaque film candidat selon le genre, le synopsis et la saga.
    """
    meme_genre = catalogue.genre_code[candidats] == catalogue.genre_code[position]

    similarite_histoire = (
        catalogue.tfidf[candidats] @ catalogue.tfidf[position].T
    ).toarray().ravel()

    meme_saga = (
        (catalogue.saga[candidats] == catalogue.saga[position])
        & (catalogue.saga[position] != "")
    )

    ressemblance = (
        POIDS_REDONDANCE_GENRE * meme_genre
        + POIDS_REDONDANCE_HISTOIRE * similarite_histoire
        + POIDS_REDONDANCE_SAGA * meme_saga
    )

    return np.clip(ressemblance, 0, 1)


def selectionner(
    catalogue: Catalogue,
    scores: np.ndarray,
    parametres: dict[str, Any],
    films_exclus: list[int] | tuple[int, ...] = (),
    position_source: int | None = None,
    nombre_recommandations: int | None = None,
    filtre: np.ndarray | None = None,
    repartition_cible: dict[int, float] | None = None,
) -> list[int]:
    """Sélectionne les films recommandés selon leur pertinence,
    leur diversité, la répartition cible des genres et la règle saga.
    """
    nombre_recommandations = nombre_recommandations or parametres["nb_reco"]

    scores_admissibles = _scores_admissibles(
        catalogue,
        scores,
        parametres["note_min"],
        films_exclus,
        position_source,
        filtre,
    )

    # Classement des films admissibles
    films_ordonnes = np.argsort(
        -np.round(scores_admissibles, 9),
        kind="stable",
    )
    films_admissibles = films_ordonnes[
        np.isfinite(scores_admissibles[films_ordonnes])
    ]

    # Calibrage de la répartition des genres
    coefficient_calibrage = (
        COEFFICIENT_CALIBRAGE * parametres["calibrage"]
        if repartition_cible else 0.0
    )

    candidats = _preselectionner_candidats(
        catalogue,
        films_admissibles,
        nombre_recommandations,
        coefficient_calibrage > 0,
        repartition_cible,
    )

    if len(candidats) == 0:
        return []

    films_selectionnes = _choix_diversifie(
        catalogue,
        scores_admissibles,
        candidats,
        nombre_recommandations,
        parametres["diversite"],
        coefficient_calibrage,
        repartition_cible,
    )

    _regle_saga(
        catalogue,
        parametres["saga"],
        films_admissibles,
        position_source,
        films_selectionnes,
    )

    return films_selectionnes


def _scores_admissibles(
    catalogue: Catalogue,
    scores: np.ndarray,
    note_minimale: float,
    films_exclus: list[int] | tuple[int, ...],
    position_source: int | None,
    filtre: np.ndarray | None,
) -> np.ndarray:
    """Retourne une copie des scores avec les films non admissibles
    marqués par un score de −∞.
    """
    
    scores_admissibles = scores.astype(float)

    if position_source is not None:
        scores_admissibles[position_source] = -np.inf

    scores_admissibles[list(films_exclus)] = -np.inf

    if note_minimale > 0:
        notes_insuffisantes = (catalogue.note < note_minimale) | np.isnan(catalogue.note)
        scores_admissibles[notes_insuffisantes] = -np.inf
    
    if filtre is not None:
        scores_admissibles[~filtre] = -np.inf

    return scores_admissibles


def _preselectionner_candidats(
    catalogue: Catalogue,
    films_admissibles: np.ndarray,
    nombre_recommandations: int,
    calibrage_actif: bool,
    repartition_cible: dict[int, float] | None,
) -> np.ndarray:
    """Présélectionne les films admissibles les mieux classés
    et complète la sélection par genre si le calibrage est actif.
    """
    
    candidats = films_admissibles[: max(NOMBRE_MIN_CANDIDATS, nombre_recommandations * MULTIPLICATEUR_CANDIDATS)]

    if not calibrage_actif:
        return candidats
    
    films_supplementaires = []
    genres_admissibles = catalogue.genre_code[films_admissibles]
    for code_genre in repartition_cible:
        films_du_genre = films_admissibles[genres_admissibles == code_genre]
        films_supplementaires.append(films_du_genre[:NOMBRE_CANDIDATS_PAR_GENRE])

    candidats = np.concatenate([candidats, *films_supplementaires])
    candidats = np.array(list(dict.fromkeys(candidats)), dtype=int)
    
    return candidats


def _choix_diversifie(
    catalogue: Catalogue,
    scores_admissibles: np.ndarray,
    candidats: np.ndarray,
    nombre_recommandations: int,
    diversite: float,
    coefficient_calibrage: float,
    repartition_cible: dict[int, float] | None,
) -> list[int]:
    """Sélectionne les films selon leur pertinence, leur redondance
    et la répartition cible des genres.
    """
    poids_pertinence = 1 - COEFFICIENT_DIVERSITE * diversite
    poids_redondance = 1 - poids_pertinence
    calibrage_actif = coefficient_calibrage > 0

    pertinence = scores_admissibles[candidats]
    pertinence_minimale = pertinence.min()
    pertinence_maximale = pertinence.max()

    if pertinence_maximale > pertinence_minimale:
        pertinence = (
            (pertinence - pertinence_minimale)
            / (pertinence_maximale - pertinence_minimale)
        )
    else:
        pertinence = np.ones(len(candidats))

    films_selectionnes = []
    redondance_maximale = np.zeros(len(candidats))
    deja_selectionnes = np.zeros(len(candidats), dtype=bool)

    if calibrage_actif:
        genres_candidats = catalogue.genre_code[candidats]
        proportions_cibles = np.array([
            repartition_cible.get(code_genre, 0.0)
            for code_genre in genres_candidats
        ])
        nombre_selectionnes_par_genre = defaultdict(int)

    nombre_selections = min(nombre_recommandations, len(candidats))

    for indice_selection in range(nombre_selections):
        scores_mmr = (
            poids_pertinence * pertinence
            - poids_redondance * redondance_maximale
        )

        # Calibrage de la répartition des genres
        if calibrage_actif:
            nombres_attendus = proportions_cibles * (indice_selection + 1)

            nombres_actuels = np.array([
                nombre_selectionnes_par_genre[code_genre]
                for code_genre in genres_candidats
            ])

            deficit = nombres_attendus - nombres_actuels
            scores_mmr = scores_mmr + coefficient_calibrage * np.clip(deficit, 0, 1)

        # Sélection du meilleur candidat restant
        scores_mmr[deja_selectionnes] = -np.inf
        indice_candidat = np.argmax(scores_mmr)
        position = int(candidats[indice_candidat])

        deja_selectionnes[indice_candidat] = True
        films_selectionnes.append(position)

        if calibrage_actif:
            nombre_selectionnes_par_genre[genres_candidats[indice_candidat]] += 1

        # Actualisation de la redondance pour la prochaine sélection
        if poids_redondance > 0 and indice_selection + 1 < nombre_selections:
            redondance = _ressemblance_entre(
                catalogue,
                candidats,
                position,
            )
            redondance_maximale = np.maximum(redondance_maximale, redondance)

    return films_selectionnes


def _regle_saga(
    catalogue: Catalogue,
    saga_active: bool,
    films_admissibles: np.ndarray,
    position_source: int | None,
    films_selectionnes: list[int],
) -> None:
    """Garantit, si possible, la présence d'un autre volet
    de la saga du film source en modifiant directement
    la liste des films sélectionnés.
    """
    if position_source is None or not saga_active:
        return

    saga_source = catalogue.saga[position_source]

    if not saga_source:
        return

    if any(
        catalogue.saga[position] == saga_source
        for position in films_selectionnes
    ):
        return

    for position in films_admissibles:
        if catalogue.saga[position] == saga_source:
            films_selectionnes[-1] = int(position)
            return
