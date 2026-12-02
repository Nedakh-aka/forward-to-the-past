"""Construction du profil des membres et calcul de leurs préférences.

Combine les préférences déclarées et les interactions avec les films.
Les interactions sont pondérées selon leur intensité et leur récence.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from config.reglages_moteur import (
    BASE_DEMI_VIE_RECENCE,
    FORCE_LIKE,
    FORCE_LISTE,
    FORCE_NOTE_4,
    FORCE_NOTE_5,
    FORCE_REJET,
    SEUIL_NOTE_POSITIVE,
    SEUIL_NOTE_EXCELLENTE,
    SEUIL_NOTE_NEGATIVE,
)
from donnees.catalogue import Catalogue
from outils.calcul import normaliser_par_somme


@dataclass
class Profil:
    """Représente les préférences déclarées et les interactions d'un membre.

    Les films sont identifiés par leur position dans le catalogue.
    Les listes signaux, force et dates sont alignées.
    Les listes detestes et dates_neg sont également alignées.
    """
    genres: list[str] = field(default_factory=list)
    decennies: list[int] = field(default_factory=list)
    format_duree: str = "indifferent"
    origine: str = "indifferent"
    style: str = "indifferent"

     # Interactions avec les films
    aimes: list[int] = field(default_factory=list)
    detestes: list[int] = field(default_factory=list)
    vus: set[int] = field(default_factory=set)
    liste: set[int] = field(default_factory=set)

    uid: int | None = None

    # Signaux positifs : films aimés puis films à voir non aimés et non rejetés
    signaux: list[int] = field(default_factory=list)
    force: list[float] = field(default_factory=list)
    dates: list[str] = field(default_factory=list)

    # Dates des signaux négatifs
    dates_neg: list[str] = field(default_factory=list)


def profil_membre(
    catalogue: Catalogue,
    preferences: dict,
    interactions: dict,
    uid: int | None = None,
) -> Profil:
    """Construit le profil d'un membre à partir de ses préférences et interactions."""
    positions = catalogue.position
    dates = interactions.get("_dates", {})
    notes = interactions.get("note", {})

    force_aimes = _force_des_films_aimes(interactions, notes)

    aimes = _films_aimes(positions, force_aimes)
    detestes = _films_detestes(positions, interactions, notes, force_aimes)
    liste = _films_a_voir(positions, interactions)
    vus = _films_vus(positions, interactions)

    signaux, forces, dates_signaux = _construire_signaux(
        aimes,
        detestes,
        liste,
        force_aimes,
        dates,
    )

    return Profil(
        genres=preferences["genres"],
        decennies=[int(decennie) for decennie in preferences["decennies"]],
        format_duree=preferences["format_duree"],
        origine=preferences["origine"],
        style=preferences["style"],
        aimes=[positions[tconst] for tconst in aimes],
        detestes=[positions[tconst] for tconst in detestes],
        vus={positions[tconst] for tconst in vus},
        liste={positions[tconst] for tconst in liste},
        uid=uid,
        signaux=[positions[tconst] for tconst in signaux],
        force=forces,
        dates=dates_signaux,
        dates_neg=[dates.get(tconst, "") for tconst in detestes],
    )


def _force_des_films_aimes(
    interactions: dict,
    notes: dict[str, float | None],
) -> dict[str, float]:
    """Associe aux films aimés une intensité de signal positif."""
    forces = {}

    for tconst in interactions.get("like", {}):
        forces[tconst] = FORCE_LIKE

    for tconst, note in notes.items():
        if note is None:
            continue

        if note >= SEUIL_NOTE_EXCELLENTE:
            forces[tconst] = FORCE_NOTE_5
        elif note >= SEUIL_NOTE_POSITIVE:
            forces[tconst] = FORCE_NOTE_4

    return forces


def _films_aimes(
    positions: dict[str, int],
    forces: dict[str, float],
) -> list[str]:
    """Retourne les identifiants des films aimés présents dans le catalogue."""
    return [tconst for tconst in forces if tconst in positions]


def _films_detestes(
    positions: dict[str, int],
    interactions: dict,
    notes: dict[str, float | None],
    forces: dict[str, float],
) -> list[str]:
    """Retourne les films rejetés ou mal notés, sans signal positif."""
    rejets = list(interactions.get("dislike", {}))

    mauvaises_notes = [
        tconst for tconst, note in notes.items()
        if note is not None and note != 0 and note <= SEUIL_NOTE_NEGATIVE
    ]

    detestes = list(dict.fromkeys(rejets + mauvaises_notes))

    return [
        tconst for tconst in detestes
        if tconst in positions and tconst not in forces
    ]


def _films_a_voir(
    positions: dict[str, int],
    interactions: dict,
) -> list[str]:
    """Retourne les identifiants des films à voir présents dans le catalogue."""
    return [
        tconst for tconst in interactions.get("liste", {})
        if tconst in positions
    ]


def _films_vus(
    positions: dict[str, int],
    interactions: dict,
) -> set[str]:
    """Retourne les identifiants des films considérés comme déjà vus."""
    vus = set()

    for type_interaction in ("vu", "note", "like", "dislike"):
        for tconst in interactions.get(type_interaction, {}):
            if tconst in positions:
                vus.add(tconst)

    return vus


def _construire_signaux(
    aimes: list[str],
    detestes: list[str],
    liste: list[str],
    forces_aimes: dict[str, float],
    dates: dict[str, str],
) -> tuple[list[str], list[float], list[str]]:
    """Construit les listes alignées des signaux positifs, forces et dates."""
    liste_signaux = [
        tconst for tconst in liste
        if tconst not in aimes and tconst not in detestes
    ]

    signaux = aimes + liste_signaux

    forces = [forces_aimes[tconst] for tconst in aimes]
    forces.extend([FORCE_LISTE] * len(liste_signaux))

    dates_signaux = [dates.get(tconst, "") for tconst in signaux]

    return signaux, forces, dates_signaux


def poids_recence(dates: list[str], recence: float) -> np.ndarray:
    """Pondère les interactions selon leur rang d'ancienneté.

    L'interaction la plus récente reçoit un poids de 1.
    Le poids décroît exponentiellement avec le rang d'ancienneté.
    Une réactivité nulle attribue un poids de 1 à toutes les interactions.

    La récence doit être finie et positive ou nulle.
    """
    nombre_dates = len(dates)

    ordre = sorted(
        range(nombre_dates),
        key=lambda indice: (dates[indice], indice),
        reverse=True,
    )

    rangs = np.empty(nombre_dates)
    rangs[ordre] = np.arange(nombre_dates)

    exposants = rangs * recence / BASE_DEMI_VIE_RECENCE

    return 0.5 ** exposants


def distribution_gouts_genres(
    catalogue: Catalogue,
    profil: Profil,
    parametres: dict,
) -> np.ndarray:
    """Calcule la distribution des goûts du membre par genre.

    Combine les préférences déclarées et les préférences déduites
    des interactions. En l'absence de signaux positifs, seules les
    préférences déclarées sont prises en compte.
    """
    gouts_declares = _gouts_declares(catalogue, profil)

    if not profil.signaux:
        return gouts_declares

    gouts_historiques = _gouts_historiques(
        catalogue,
        profil,
        float(parametres["recence"]),
    )

    return _combiner_gouts(
        gouts_declares,
        gouts_historiques,
        float(parametres["declare"]),
        float(parametres["historique"]),
    )


def _gouts_declares(
    catalogue: Catalogue,
    profil: Profil,
) -> np.ndarray:
    """Répartit uniformément les poids entre les genres déclarés du membre."""
    nombre_genres = len(catalogue.genres)
    distribution = np.zeros(nombre_genres)

    for genre in profil.genres:
        if genre in catalogue.genres:
            indice = catalogue.genres.index(genre)
            distribution[indice] = 1.0

    return normaliser_par_somme(distribution)


def _gouts_historiques(
    catalogue: Catalogue,
    profil: Profil,
    recence: float,
) -> np.ndarray:
    """Calcule la distribution des goûts à partir des interactions du membre."""
    nombre_genres = len(catalogue.genres)

    # Signaux positifs
    signaux = np.array(profil.signaux, dtype=int)
    forces = np.asarray(profil.force, dtype=float)
    poids_positifs = forces * poids_recence(profil.dates, recence)

    genres_positifs = catalogue.genre_code[signaux]
    genres_valides = genres_positifs >= 0

    distribution_positive = np.bincount(
        genres_positifs[genres_valides],
        weights=poids_positifs[genres_valides],
        minlength=nombre_genres,
    )

    # Signaux négatifs
    detestes = np.array(profil.detestes, dtype=int)
    poids_negatifs = poids_recence(profil.dates_neg, recence)

    genres_negatifs = catalogue.genre_code[detestes]
    genres_valides = genres_negatifs >= 0

    distribution_negative = np.bincount(
        genres_negatifs[genres_valides],
        weights=poids_negatifs[genres_valides],
        minlength=nombre_genres,
    )

    # Application des rejets
    distribution = np.maximum(
        distribution_positive - FORCE_REJET * distribution_negative,
        0,
    )

    return normaliser_par_somme(distribution)


def _combiner_gouts(
    gouts_declares: np.ndarray,
    gouts_historiques: np.ndarray,
    poids_declares: float,
    poids_historique: float,
) -> np.ndarray:
    """Combine les distributions déclarée et historique selon leurs poids."""
    distribution = (
        poids_declares * gouts_declares
        + poids_historique * gouts_historiques
    )

    return normaliser_par_somme(distribution)