"""Moteur de recommandation multicritère.

Calcule des recommandations à partir d'un film de référence
ou du profil d'un membre.

Combine les critères pondérés, sélectionne les films
et conserve les informations nécessaires à l'explication
des recommandations.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Literal, Any

import numpy as np
import pandas as pd

from config.reglages_moteur import (
    COMPOSANTES,
    DECENNIES,
    FORMATS_DUREE,
    BONUS_POPULARITE,
    BONUS_ORIGINE,
    BONUS_QUALITE_PEPITES,
    BASE_AJUSTEMENT_PREFERENCES,
    TOLERANCE_DUREE_SIMILAIRE,
    TOLERANCE_DUREE_HISTORIQUE,
    COEFFICIENT_PENALITE_HISTOIRE,
    SEUIL_REPARTITION_GENRES,
    AFFINITE_DECENNIE_VOISINE,
)
from donnees.catalogue import Catalogue
from moteur.communaute import Communaute
from moteur.profil_membre import Profil, distribution_gouts_genres, poids_recence
from moteur.selection import selectionner
from outils.calcul import proximite, normaliser_par_maximum


@dataclass
class Resultat:
    """Résultat d'une recommandation : films choisis, score de chaque film du catalogue, valeur de chaque critère
    (composantes) et poids utilisés — de quoi expliquer chaque choix.
    """
    indices: list[int]
    scores: np.ndarray
    composantes: dict[str, np.ndarray]
    poids: dict[str, float]
    mode: Literal["film", "membre"]
    source: int | None = None
    contexte: dict[str, Any] = field(default_factory=dict)

    def score_100(self, position: int) -> int:
        """Ramène le score du film sur 100 pour l'affichage,
        avec un plafonnement à 99.
        """
        maximum_autres_criteres = sum(
            poids
            for critere, poids in self.poids.items()
            if critere != "popularite" and poids > 0
        )
        maximum_popularite = abs(self.poids["popularite"])

        score_maximum_theorique = maximum_autres_criteres + maximum_popularite
        if score_maximum_theorique == 0:
            return 0

        score = round(100 * self.scores[position] / score_maximum_theorique)

        return min(max(score, 0), 99)


    def contributions(self, position: int) -> dict[str, float]:
        """Calcule la contribution pondérée de chaque critère
        au score du film.
        """
        return {
            critere: float(self.poids[critere] * valeurs[position])
            for critere, valeurs in self.composantes.items()
        }


def credit_commun(
    identifiants_personnes: tuple[str, ...],
    index_personnes: dict[str, np.ndarray],
    nombre_personnes_par_film: np.ndarray,
    poids: dict[str, float] | None = None,
) -> np.ndarray:
    """Calcule un bonus pour chaque film selon les personnes
    partagées avec le film de référence.

    Le bonus tient compte du nombre de personnes créditées
    dans chaque film et de leur poids individuel, si fourni.
    """
    bonus = np.zeros(len(nombre_personnes_par_film))
    nombre_personnes_reference = len(identifiants_personnes)
    for personne in identifiants_personnes:
        films = index_personnes[personne]
        poids_personne = poids[personne] if poids is not None else 1
        denominateur = np.sqrt(nombre_personnes_reference * nombre_personnes_par_film[films])
        bonus[films] += poids_personne / denominateur

    return bonus


def similaires(
    catalogue: Catalogue,
    position: int,
    parametres: dict[str, Any],
    communaute: Communaute | None = None,
    films_exclus: list[int] | tuple[int, ...] = (),
    nombre_recommandations: int | None = None,
) -> Resultat:
    """Recommande des films similaires à un film de référence
    selon les critères pondérés du moteur.
    """
    # Genre
    genre_reference = catalogue.genre_code[position]
    meme_genre = catalogue.genre_code == genre_reference
    genre_connu = genre_reference >= 0

    composante_genre = (meme_genre & genre_connu).astype(float)

    # Casting
    bonus_casting = credit_commun(
        catalogue.acteurs[position],
        catalogue.index_acteurs,
        catalogue.tailles_acteurs,
        catalogue.poids_acteur,
    )

    # Realisation
    bonus_realisation = credit_commun(
        catalogue.real[position],
        catalogue.index_real,
        catalogue.tailles_real,
    )

    # Communaute
    if communaute is not None:
        similarites = communaute.similarites_films(position)
        composante_communaute = normaliser_par_maximum(
            similarites,
            exclure=position,
        )
    else:
        composante_communaute = np.zeros(catalogue.n)

    composantes = {
        "genre": composante_genre,
        "epoque": proximite(
            catalogue.annee,
            catalogue.annee[position],
            parametres["tolerance"],
        ),
        "duree": proximite(
            catalogue.duree,
            catalogue.duree[position],
            TOLERANCE_DUREE_SIMILAIRE,
        ),
        "histoire": normaliser_par_maximum(
            catalogue.sim_resume(position),
            exclure=position,
        ),
        "casting": normaliser_par_maximum(bonus_casting, exclure=position),
        "realisation": normaliser_par_maximum(bonus_realisation, exclure=position),
        "communaute": composante_communaute,
        "qualite": catalogue.qualite,
        "popularite": (catalogue.pop - 0.5) * 2,
        "francais": catalogue.fr.astype(float),
    }
    poids = {
        critere: float(parametres[critere])
        for critere in COMPOSANTES
    }
    score = sum(
        poids[critere] * composantes[critere]
        for critere in COMPOSANTES
    )
    films_selectionnes = selectionner(
        catalogue,
        score,
        parametres,
        films_exclus=films_exclus,
        position_source=position,
        nombre_recommandations=nombre_recommandations,
    )

    return Resultat(films_selectionnes, score, composantes, poids, "film", source=position)


def pour_toi(
    catalogue: Catalogue,
    profil: Profil,
    parametres: dict[str, Any],
    communaute: Communaute | None = None,
    nombre_recommandations: int | None = None,
    filtre: np.ndarray | None = None,
) -> Resultat:
    """Recommande des films adaptés aux préférences déclarées
    et à l'historique des interactions du membre.
    """
    poids_declare = float(parametres["declare"])
    poids_historique = float(parametres["historique"])
    recence = float(parametres["recence"])

    # Signaux positifs et négatifs du membre
    films_aimes = np.array(profil.aimes, dtype=int)
    films_signaux = np.array(profil.signaux, dtype=int)
    films_detestes = np.array(profil.detestes, dtype=int)

    # Pondération des signaux selon leur intensité et leur récence
    poids_signaux = (
        np.asarray(profil.force, dtype=float)
        * poids_recence(profil.dates, recence)
    )
    poids_rejets = poids_recence(profil.dates_neg, recence)

    contexte = {}

    composante_genre, repartition_cible = _critere_genre(
        catalogue,
        profil,
        parametres,
        contexte,
    )

    composante_epoque = _critere_epoque(
        catalogue,
        profil,
        films_signaux,
        poids_signaux,
        poids_declare,
        poids_historique,
    )

    composante_duree = _critere_duree(
        catalogue,
        profil,
        films_signaux,
        poids_declare,
        poids_historique,
    )

    composante_histoire, penalite_histoire = _critere_histoire(
        catalogue,
        films_signaux,
        poids_signaux,
        films_detestes,
        poids_rejets,
        contexte,
    )

    bonus_casting, bonus_realisation = _criteres_casting_realisation(
        catalogue,
        films_signaux,
        poids_signaux,
        contexte,
    )

    composante_communaute = _critere_communaute(
        catalogue,
        profil,
        communaute,
        films_aimes,
        poids_signaux,
    )

    composantes = {
        "genre": composante_genre,
        "epoque": composante_epoque,
        "duree": composante_duree,
        "histoire": composante_histoire,
        "casting": normaliser_par_maximum(
            bonus_casting,
            exclure=films_signaux,
        ),
        "realisation": normaliser_par_maximum(
            bonus_realisation,
            exclure=films_signaux,
        ),
        "communaute": composante_communaute,
        "qualite": catalogue.qualite,
        "popularite": (catalogue.pop - 0.5) * 2,
        "francais": catalogue.fr.astype(float),
    }

    poids = _poids_du_membre(
        parametres,
        profil,
        poids_declare,
    )

    score = sum(
        poids[critere] * composantes[critere]
        for critere in COMPOSANTES
    )

    score = score - COEFFICIENT_PENALITE_HISTOIRE * poids["histoire"] * penalite_histoire

    films_exclus = _films_a_exclure(
        profil,
        parametres,
    )

    films_selectionnes = selectionner(
        catalogue,
        score,
        parametres,
        films_exclus=list(films_exclus),
        nombre_recommandations=nombre_recommandations,
        filtre=filtre,
        repartition_cible=repartition_cible,
    )

    return Resultat(
        films_selectionnes,
        score,
        composantes,
        poids,
        "membre",
        contexte=contexte,
    )


def _combiner_affinites(
    affinite_declaree: float | np.ndarray,
    affinite_historique: float | np.ndarray,
    poids_declare: float,
    poids_historique: float,
    presence_signaux: bool,
) -> float | np.ndarray:
    """Combine les affinités déclarées et historiques
    selon leurs pondérations respectives.

    En l'absence de signaux positifs, retourne uniquement
    l'affinité déclarée.
    """
    if not presence_signaux:
        return affinite_declaree

    numerateur = poids_declare * affinite_declaree + poids_historique * affinite_historique
    denominateur = poids_declare + poids_historique
    if denominateur == 0:
        denominateur = 1.0

    return numerateur / denominateur


def _critere_genre(
    catalogue: Catalogue,
    profil: Profil,
    parametres: dict[str, Any],
    contexte: dict[str, Any],
) -> tuple[np.ndarray, dict[int, float]]:
    """Calcule les affinités du membre pour chaque film
    selon son genre.

    Retourne la composante genre et la répartition cible
    des genres pour la sélection des recommandations.

    Enregistre les goûts du membre dans le contexte.
    """
    repartition_gouts = distribution_gouts_genres(
        catalogue,
        profil,
        parametres,
    )
    affinites_genres = normaliser_par_maximum(repartition_gouts)
    composante_genre = np.zeros(catalogue.n)
    genres_connus = catalogue.genre_code >= 0
    composante_genre[genres_connus] = affinites_genres[catalogue.genre_code[genres_connus]]

    repartition_cible = {
        code_genre: float(proportion)
        for code_genre, proportion in enumerate(repartition_gouts)
        if round(proportion, 9) >= SEUIL_REPARTITION_GENRES
    }
    total_proportions = sum(repartition_cible.values())
    repartition_cible = {
        code_genre: proportion / total_proportions
        for code_genre, proportion in repartition_cible.items()
    }

    gouts_par_genre = (
        (catalogue.genres[code_genre], proportion)
        for code_genre, proportion in repartition_cible.items()
    )

    contexte["gouts"] = sorted(gouts_par_genre, reverse=True, key=lambda gout: gout[1])

    return composante_genre, repartition_cible


def _critere_epoque(
    catalogue: Catalogue,
    profil: Profil,
    films_signaux: np.ndarray,
    poids_signaux: np.ndarray,
    poids_declare: float,
    poids_historique: float,
) -> np.ndarray:
    """Calcule les affinités par décennie à partir des préférences
    déclarées et des signaux positifs du membre.

    Les décennies voisines des décennies déclarées bénéficient
    d'une affinité partielle.
    """
    presence_signaux = len(films_signaux) > 0

    # Affinités déclarées
    affinites_declarees = {
        decennie: 0.0
        for decennie in DECENNIES
    }

    for decennie in profil.decennies:
        decennies_associees = (
            (decennie, 1.0),
            (decennie - 10, AFFINITE_DECENNIE_VOISINE),
            (decennie + 10, AFFINITE_DECENNIE_VOISINE),
        )
        for decennie_associee, affinite in decennies_associees:
            if decennie_associee in affinites_declarees:
                affinites_declarees[decennie_associee] = max(
                    affinites_declarees[decennie_associee],
                    affinite,
                )

    # Affinités historiques
    affinites_historiques = {
        decennie: 0.0
        for decennie in DECENNIES
    }

    if presence_signaux:
        poids_par_decennie = (
            pd.Series(poids_signaux)
            .groupby(catalogue.decennie[films_signaux])
            .sum()
        )

        poids_maximum = poids_par_decennie.max()

        for decennie, poids in poids_par_decennie.items():
            if decennie in affinites_historiques:
                affinites_historiques[decennie] = poids / poids_maximum

    # Combinaison des affinités
    affinites = {
        decennie: _combiner_affinites(
            affinites_declarees[decennie],
            affinites_historiques[decennie],
            poids_declare,
            poids_historique,
            presence_signaux,
        )
        for decennie in DECENNIES
    }

    return np.array([
        affinites.get(decennie, 0.0)
        for decennie in catalogue.decennie
    ])


def _critere_duree(
    catalogue: Catalogue,
    profil: Profil,
    films_signaux: np.ndarray,
    poids_declare: float,
    poids_historique: float,
) -> np.ndarray:
    """Calcule les affinités du membre pour chaque film
    selon son format de durée déclaré et la durée médiane
    des films associés à ses signaux positifs.

    En l'absence de signaux positifs, retourne uniquement
    les affinités déclarées.
    """
    if profil.format_duree in FORMATS_DUREE:
        duree_reference, tolerance = FORMATS_DUREE[profil.format_duree]
        affinites_declarees = proximite(
            catalogue.duree,
            duree_reference,
            tolerance,
        )
    else:
        affinites_declarees = np.zeros(catalogue.n)

    if len(films_signaux) == 0:
        return affinites_declarees

    affinites_historiques = proximite(
        catalogue.duree,
        float(np.median(catalogue.duree[films_signaux])),
        TOLERANCE_DUREE_HISTORIQUE,
    )

    return _combiner_affinites(
        affinites_declarees,
        affinites_historiques,
        poids_declare,
        poids_historique,
        presence_signaux=True,
    )


def _critere_histoire(
    catalogue: Catalogue,
    films_signaux: np.ndarray,
    poids_signaux: np.ndarray,
    films_detestes: np.ndarray,
    poids_rejets: np.ndarray,
    contexte: dict[str, Any],
) -> tuple[np.ndarray, np.ndarray]:
    """Calcule les similarités narratives avec les films associés
    aux signaux positifs et les pénalités liées aux films rejetés.

    Enregistre le film de référence de chaque similarité
    positive dans le contexte.
    """
    composante_histoire = np.zeros(catalogue.n)
    penalite_histoire = np.zeros(catalogue.n)

    if len(films_signaux):
        similarites_positives = (
            catalogue.tfidf[films_signaux] @ catalogue.tfidf.T
        ).toarray()

        similarites_positives = similarites_positives * poids_signaux[:, None]
        similarites_positives[:, films_signaux] = 0

        composante_histoire = normaliser_par_maximum(
            similarites_positives.max(axis=0),
        )

        contexte["graine_histoire"] = films_signaux[
            similarites_positives.argmax(axis=0)
        ]

    if len(films_detestes):
        similarites_negatives = (
            catalogue.tfidf[films_detestes] @ catalogue.tfidf.T
        ).toarray()

        similarites_negatives = similarites_negatives * poids_rejets[:, None]
        penalite_histoire = similarites_negatives.max(axis=0)

    return composante_histoire, penalite_histoire


def _criteres_casting_realisation(
    catalogue: Catalogue,
    films_signaux: np.ndarray,
    poids_signaux: np.ndarray,
    contexte: dict[str, Any],
) -> tuple[np.ndarray, np.ndarray]:
    """Calcule les affinités brutes pour les acteurs et réalisateurs
    présents dans les films associés aux signaux positifs du membre.

    Enregistre les poids individuels des personnes dans le contexte.
    """
    poids_acteurs = defaultdict(float)
    poids_realisateurs = defaultdict(float)

    # Calcul des poids individuels des personnes
    for position, poids_signal in zip(films_signaux, poids_signaux):
        for acteur in catalogue.acteurs[position]:
            poids_acteurs[acteur] += (
                catalogue.poids_acteur[acteur] * poids_signal
            )

        for realisateur in catalogue.real[position]:
            poids_realisateurs[realisateur] += poids_signal

    bonus_casting = np.zeros(catalogue.n)
    bonus_realisation = np.zeros(catalogue.n)

    # Calcul des bonus liés aux acteurs
    for acteur, poids_acteur in poids_acteurs.items():
        films = catalogue.index_acteurs[acteur]
        denominateur = np.sqrt(catalogue.tailles_acteurs[films])
        bonus_casting[films] += poids_acteur / denominateur

    # Calcul des bonus liés aux réalisateurs
    for realisateur, poids_realisateur in poids_realisateurs.items():
        films = catalogue.index_real[realisateur]
        denominateur = np.sqrt(catalogue.tailles_real[films])
        bonus_realisation[films] += poids_realisateur / denominateur

    contexte["poids_act"] = poids_acteurs
    contexte["poids_real"] = poids_realisateurs

    return bonus_casting, bonus_realisation


def _critere_communaute(
    catalogue: Catalogue,
    profil: Profil,
    communaute: Communaute | None,
    films_aimes: np.ndarray,
    poids_signaux: np.ndarray,
) -> np.ndarray:
    """Calcule les affinités du membre à partir des goûts
    des membres ayant des préférences similaires.
    """
    if communaute is not None and len(films_aimes):
        similarites, _ = communaute.similarites_membres(
            films_aimes,
            exclure_uid=profil.uid,
            poids=poids_signaux[:len(films_aimes)],
        )

        composante_communaute = normaliser_par_maximum(
            similarites,
            exclure=films_aimes,
        )
    else:
        composante_communaute = np.zeros(catalogue.n)

    return composante_communaute


def _poids_du_membre(
    parametres: dict[str, Any],
    profil: Profil,
    poids_declare: float,
) -> dict[str, float]:
    """Ajuste les pondérations de popularité, de qualité et
    d'origine des films selon les préférences déclarées
    du membre et leur importance dans le moteur.
    """
    poids = {
        critere: float(parametres[critere])
        for critere in COMPOSANTES
    }

    bonus_popularite = BONUS_POPULARITE.get(profil.style, 0)
    bonus_qualite = BONUS_QUALITE_PEPITES if profil.style == "pepites" else 0
    bonus_francais = BONUS_ORIGINE.get(profil.origine, 0)

    coefficient_ajustement = poids_declare / BASE_AJUSTEMENT_PREFERENCES
    poids["popularite"] += bonus_popularite * coefficient_ajustement
    poids["qualite"] += bonus_qualite * coefficient_ajustement
    poids["francais"] += bonus_francais * coefficient_ajustement

    return poids


def _films_a_exclure(
    profil: Profil,
    parametres: dict[str, Any],
) -> set[int]:
    """Détermine les positions des films à exclure
    des recommandations du membre.
    """
    films_exclus = set(profil.aimes) | set(profil.detestes) | profil.liste

    if parametres["masquer_vus"]:
        films_exclus |= profil.vus

    return films_exclus

