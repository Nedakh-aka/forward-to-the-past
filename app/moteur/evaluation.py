"""Évaluation hors-ligne du moteur de recommandation.

Masque une partie des films aimés des membres et mesure
la capacité du moteur à les retrouver, en comparaison
avec une sélection populaire et une sélection aléatoire.
"""
from __future__ import annotations

from collections import defaultdict

import numpy as np
import pandas as pd

from config.reglages_moteur import (
    SEUIL_LIKES_EVALUATION,
    PROPORTION_FILMS_MASQUES,
    GRAINE_EVALUATION,
)
from donnees.catalogue import Catalogue
from moteur.communaute import Communaute
from moteur.profil_membre import Profil, profil_membre
from moteur.recommandation import pour_toi

_METHODES = ("Moteur (réglages testés)", "Les plus populaires", "Au hasard")


def evaluer(
    catalogue: Catalogue,
    interactions: list[tuple[int, str, str, float | None, str]],
    preferences_par_membre: dict,
    parametres: dict,
    nombre_recommandations: int,
    nombre_max_membres: int,
    details: bool = False,
) -> pd.DataFrame | tuple[pd.DataFrame, list[dict]]:
    """Évalue le moteur en masquant une proportion des films aimés
    de chaque membre testé.

    Compare les performances du moteur à deux méthodes de référence :
    la popularité des films et la sélection aléatoire.
    """
    generateur_aleatoire = np.random.default_rng(GRAINE_EVALUATION)
    communaute = Communaute(catalogue, interactions)
    interactions_par_membre = _interactions_par_membre(interactions)

    membres_testes = _membres_testes(
        interactions_par_membre,
        preferences_par_membre,
        nombre_max_membres,
        generateur_aleatoire,
    )

    bilan = _Bilan()
    ordre_popularite = np.argsort(-catalogue.entrees, kind="stable")
    exemples = []

    parametres_evaluation = dict(parametres, masquer_vus=True)

    positions_catalogue = np.arange(catalogue.n)

    for id_membre in membres_testes:
        positions_masquees, profil = _cacher_une_partie(
            catalogue,
            interactions_par_membre[id_membre],
            preferences_par_membre[id_membre],
            id_membre,
            PROPORTION_FILMS_MASQUES,
            generateur_aleatoire,
        )

        if not positions_masquees:
            continue

        films_connus = profil.vus.union(
            profil.aimes,
            profil.detestes,
            profil.liste,
        )

        recommandations_moteur = pour_toi(
            catalogue,
            profil,
            parametres_evaluation,
            communaute,
            nombre_recommandations=nombre_recommandations,
        ).indices

        if details:
            exemples.append({
                "uid": id_membre,
                "caches": sorted(positions_masquees),
                "reco": recommandations_moteur,
                "aimes": profil.aimes[-8:],
            })

        recommandations_populaires = [
            int(position)
            for position in ordre_popularite
            if position not in films_connus
        ][:nombre_recommandations]

        films_disponibles = np.setdiff1d(
            positions_catalogue,
            list(films_connus),
        )

        recommandations_aleatoires = generateur_aleatoire.choice(
            films_disponibles,
            nombre_recommandations,
            replace=False,
        ).tolist()

        selections = (
            recommandations_moteur,
            recommandations_populaires,
            recommandations_aleatoires,
        )

        for methode, recommandations in zip(_METHODES, selections):
            bilan.ajouter(
                catalogue,
                methode,
                recommandations,
                positions_masquees,
                nombre_recommandations,
            )

    resultats = bilan.tableau(catalogue, nombre_recommandations)

    if details:
        return resultats, exemples

    return resultats


def _interactions_par_membre(
    interactions: list[tuple[int, str, str, float | None, str]],
) -> dict:
    """Regroupe les interactions par membre et par type, en conservant
    la date de dernière interaction avec chaque film.
    """
    interactions_par_membre = defaultdict(lambda: defaultdict(dict))

    for id_membre, tconst, type_interaction, valeur, date in interactions:
        interactions_par_membre[id_membre][type_interaction][tconst] = valeur

        dates = interactions_par_membre[id_membre]["_dates"]
        dates[tconst] = max(date, dates.get(tconst, ""))

    return interactions_par_membre


def _membres_testes(
    interactions_par_membre: dict,
    preferences_par_membre: dict,
    nombre_max_membres: int,
    generateur_aleatoire: np.random.Generator,
) -> list[int]:
    """Sélectionne les membres éligibles à l'évaluation et les échantillonne
    aléatoirement si leur nombre dépasse la limite demandée.
    """
    candidats = [
        id_membre
        for id_membre in sorted(interactions_par_membre)
        if id_membre in preferences_par_membre
        and len(interactions_par_membre[id_membre]["like"]) >= SEUIL_LIKES_EVALUATION
    ]

    if len(candidats) > nombre_max_membres:
        candidats = generateur_aleatoire.choice(
            candidats,
            nombre_max_membres,
            replace=False,
        ).tolist()

        candidats.sort()

    return candidats


def _cacher_une_partie(
    catalogue: Catalogue,
    interactions: dict,
    preferences: dict,
    id_membre: int,
    proportion_masquee: float,
    generateur_aleatoire: np.random.Generator,
) -> tuple[set[int], Profil]:
    """Masque aléatoirement une proportion des films aimés et leurs
    interactions associées, puis reconstruit le profil du membre.
    """
    interactions_modifiees = {
        type_interaction: dict(valeurs)
        for type_interaction, valeurs in interactions.items()
    }

    films_aimes = list(interactions_modifiees["like"])
    generateur_aleatoire.shuffle(films_aimes)

    nombre_films_masques = max(
        1,
        round(len(films_aimes) * proportion_masquee),
    )

    films_masques = films_aimes[:nombre_films_masques]
    films_conserves = films_aimes[nombre_films_masques:]

    positions_masquees = {
        catalogue.position[tconst]
        for tconst in films_masques
        if tconst in catalogue.position
    }

    interactions_modifiees["like"] = {
        tconst: None
        for tconst in films_conserves
    }

    for tconst in films_masques:
        for type_interaction in ("vu", "note", "liste"):
            interactions_modifiees.get(type_interaction, {}).pop(tconst, None)

    profil = profil_membre(
        catalogue,
        preferences,
        interactions_modifiees,
        id_membre,
    )

    return positions_masquees, profil


class _Bilan:
    """Accumule les métriques des membres testés pour chaque méthode
    de recommandation et construit le tableau récapitulatif.
    """

    def __init__(self) -> None:
        """Initialise les collections de métriques pour chaque méthode évaluée."""
        self.reussites: dict[str, list[bool]] = {
            methode: [] for methode in _METHODES
        }
        self.precisions: dict[str, list[float]] = {
            methode: [] for methode in _METHODES
        }
        self.rappels: dict[str, list[float]] = {
            methode: [] for methode in _METHODES
        }
        self.films_recommandes: dict[str, set[int]] = {
            methode: set() for methode in _METHODES
        }
        self.nombres_genres: dict[str, list[int]] = {
            methode: [] for methode in _METHODES
        }
        self.popularites_moyennes: dict[str, list[float]] = {
            methode: [] for methode in _METHODES
        }

    def ajouter(
        self,
        catalogue: Catalogue,
        methode: str,
        recommandations: list[int],
        positions_masquees: set[int],
        nombre_recommandations: int,
    ) -> None:
        """Calcule et enregistre les métriques d'une sélection de films."""
        films_recommandes = set(recommandations)
        films_retrouves = films_recommandes & positions_masquees
        nombre_films_retrouves = len(films_retrouves)

        self.reussites[methode].append(nombre_films_retrouves > 0)
        self.precisions[methode].append(
            nombre_films_retrouves / nombre_recommandations
        )
        self.rappels[methode].append(
            nombre_films_retrouves / len(positions_masquees)
        )

        self.films_recommandes[methode].update(films_recommandes)

        genres_recommandes = {
            catalogue.genre_code[position]
            for position in recommandations
        }
        self.nombres_genres[methode].append(len(genres_recommandes))

        popularite_moyenne = (
            float(np.mean(catalogue.pop[recommandations]))
            if recommandations
            else 0.0
        )
        self.popularites_moyennes[methode].append(popularite_moyenne)

    def tableau(
        self,
        catalogue: Catalogue,
        nombre_recommandations: int,
    ) -> pd.DataFrame:
        """Agrège les métriques de chaque méthode dans un tableau comparatif."""
        resultats = []

        for methode in _METHODES:
            nombre_membres_testes = len(self.reussites[methode])

            if nombre_membres_testes == 0:
                continue

            taux_reussite = np.mean(self.reussites[methode])
            precision_moyenne = np.mean(self.precisions[methode])
            rappel_moyen = np.mean(self.rappels[methode])

            couverture_catalogue = (
                len(self.films_recommandes[methode]) / catalogue.n
            )

            nombre_moyen_genres = float(
                np.mean(self.nombres_genres[methode])
            )
            popularite_moyenne = float(
                np.mean(self.popularites_moyennes[methode])
            )

            resultats.append({
                "Méthode": methode,
                "Membres testés": nombre_membres_testes,
                f"Taux de réussite @{nombre_recommandations}": taux_reussite,
                f"Précision @{nombre_recommandations}": precision_moyenne,
                f"Rappel @{nombre_recommandations}": rappel_moyen,
                "Couverture catalogue": couverture_catalogue,
                "Genres différents / sélection": nombre_moyen_genres,
                "Popularité moyenne (0-1)": popularite_moyenne,
            })

        return pd.DataFrame(resultats)
