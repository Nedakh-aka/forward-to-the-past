"""Filtrage collaboratif fondé sur les interactions des membres.

Identifie les films appréciés par les mêmes membres,
les membres aux goûts similaires et les tendances récentes.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np
from scipy import sparse

from donnees.catalogue import Catalogue
from config.reglages_moteur import SEUIL_NOTE_POSITIVE


class Communaute:
    """Représente les interactions positives des membres avec les films.

    Les interactions sont stockées dans une matrice creuse binaire,
    dont les lignes représentent les membres et les colonnes les films.
    Seuls les membres ayant au moins un film apprécié sont représentés.
    """

    def __init__(
        self,
        catalogue: Catalogue,
        interactions: list[tuple[int, str, str, float | None, str]],
    ) -> None:
        """Construit la matrice des films appréciés par les membres
        et conserve les dates des interactions positives.
        """
        films_aimes_par_membre: dict[int, set[int]] = defaultdict(set)
        self.dates: list[tuple[int, str]] = []
        for uid, tconst, type_interaction, valeur, date in interactions:
            position = catalogue.position.get(tconst)
            if position is None:
                continue

            est_like = type_interaction == "like"
            
            est_bonne_note = (
                type_interaction == "note"
                and valeur is not None
                and valeur >= SEUIL_NOTE_POSITIVE
            )
            if est_like or est_bonne_note:
                films_aimes_par_membre[uid].add(position)
                self.dates.append((position, date))

        self.uids = sorted(films_aimes_par_membre)
        self.position_membre = {
            uid: position
            for position, uid in enumerate(self.uids)
        }

        lignes = []
        colonnes = []
        for uid in self.uids:
            position = self.position_membre[uid]
            films_aimes = films_aimes_par_membre[uid]
            
            lignes.extend([position] * len(films_aimes))
            colonnes.extend(films_aimes)

        valeurs = np.ones(len(lignes), dtype=np.float32)
        coordonnees = (lignes, colonnes)
        dimensions = (len(self.uids), catalogue.n)

        self.matrice_interactions = sparse.csr_matrix(
            (valeurs, coordonnees),
            shape=dimensions,
        )

        # Format CSR pour optimiser les accès par film.
        self.matrice_interactions_transposee = self.matrice_interactions.T.tocsr()

        self.nombre_membres_par_film = np.asarray(
            self.matrice_interactions.sum(axis=0)
        ).ravel()

        self.nombre_films_par_membre = np.asarray(
            self.matrice_interactions.sum(axis=1)
        ).ravel()

        self.nombre_films = catalogue.n


    def similarites_films(self, position: int) -> np.ndarray:
        """Calcule la similarité cosinus entre le film de référence
        et chaque film du catalogue selon les membres qui les apprécient.
        """
        nombre_membres_reference = self.nombre_membres_par_film[position]

        if nombre_membres_reference == 0:
            return np.zeros(self.nombre_films)

        vecteur_reference = self.matrice_interactions_transposee[position].T

        produit_scalaire = self.matrice_interactions_transposee @ vecteur_reference
        nombre_membres_communs = produit_scalaire.toarray().ravel()

        produit_effectifs = self.nombre_membres_par_film * nombre_membres_reference
        denominateur = np.sqrt(np.maximum(produit_effectifs, 1))

        return nombre_membres_communs / denominateur
    

    def similarites_membres(
        self,
        films_aimes: list[int] | np.ndarray,
        exclure_uid: int | None = None,
        nombre_voisins: int = 25,
        poids: np.ndarray | None = None,
    ) -> tuple[np.ndarray, list[tuple[int, float]]]:
        """Identifie les membres aux goûts les plus proches du membre
        de référence et calcule les scores collaboratifs des films.
        """
        if len(self.uids) == 0 or len(films_aimes) == 0:
            return np.zeros(self.nombre_films), []

        vecteur_reference = np.zeros(
            self.nombre_films,
            dtype=np.float32,
        )

        if poids is None:
            vecteur_reference[films_aimes] = 1
        else:
            vecteur_reference[films_aimes] = np.asarray(
                poids,
                dtype=np.float32,
            )

        produit_scalaire = self.matrice_interactions @ vecteur_reference

        normes_membres = np.sqrt(self.nombre_films_par_membre)
        norme_reference = float(np.sqrt((vecteur_reference ** 2).sum()))

        denominateur = normes_membres * max(norme_reference, 1e-9)

        similarites = produit_scalaire / denominateur

        if exclure_uid in self.position_membre:
            position_exclue = self.position_membre[exclure_uid]
            similarites[position_exclue] = 0

        positions_voisins = np.argsort(-similarites)[:nombre_voisins]
        positions_voisins = positions_voisins[
            similarites[positions_voisins] > 0
        ]

        if len(positions_voisins) == 0:
            return np.zeros(self.nombre_films), []

        matrice_voisins = self.matrice_interactions[positions_voisins]
        similarites_voisins = similarites[positions_voisins]

        scores_films = np.asarray(
            matrice_voisins.T @ similarites_voisins
        ).ravel()

        voisins = [
            (self.uids[position], float(similarites[position]))
            for position in positions_voisins
        ]

        return scores_films, voisins

    def tendances(self, jours: int = 30) -> np.ndarray:
        """Compte les interactions positives récentes pour chaque film."""
        date_limite = (datetime.now() - timedelta(days=jours)).strftime("%Y-%m-%d")
        nombre_interactions_positives = np.zeros(self.nombre_films)
        for position, date in self.dates:
            if date >= date_limite:
                nombre_interactions_positives[position] += 1
        return nombre_interactions_positives
