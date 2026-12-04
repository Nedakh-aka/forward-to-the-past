"""Gestion des interactions des membres avec les films.

Gère les réactions, les films à voir, les films vus,
les notes et la version du cache communautaire.
"""
from __future__ import annotations

from config.donnees import TYPES_INTERACTION
from donnees.base import connexion, maintenant


def interactions(id_membre: int) -> dict:
    """Regroupe les interactions d'un membre par type et par film,
    en conservant la date de dernière interaction avec chaque film.
    """
    interactions_membre = {
        type_interaction: {}
        for type_interaction in TYPES_INTERACTION
    }
    dates = {}

    with connexion() as con:
        lignes = con.execute(
            """
            SELECT tconst, type, valeur, date
            FROM interactions
            WHERE utilisateur_id = ?
            ORDER BY date
            """,
            (id_membre,),
        )

        for ligne in lignes:
            tconst = ligne["tconst"]
            interactions_membre[ligne["type"]][tconst] = ligne["valeur"]
            dates[tconst] = ligne["date"]

    interactions_membre["_dates"] = dates

    return interactions_membre


def basculer(
    id_membre: int,
    tconst: str,
    type_interaction: str,
    source: str = "",
) -> bool:
    """Active ou désactive une interaction. Retourne True si elle devient active."""
    with connexion() as con:
        interaction_existante = con.execute(
            """
            SELECT id
            FROM interactions
            WHERE utilisateur_id = ? AND tconst = ? AND type = ?
            """,
            (id_membre, tconst, type_interaction),
        ).fetchone()

        if interaction_existante is not None:
            con.execute(
                "DELETE FROM interactions WHERE id = ?",
                (interaction_existante["id"],),
            )
            return False

        con.execute(
            """
            INSERT INTO interactions(utilisateur_id, tconst, type, valeur, source, date)
            VALUES(?, ?, ?, ?, ?, ?)
            """,
            (id_membre, tconst, type_interaction, None, source, maintenant()),
        )

        # Les réactions like et dislike s'excluent mutuellement
        # et retirent le film de la liste « À voir ».
        type_oppose = {
            "like": "dislike",
            "dislike": "like",
        }.get(type_interaction)

        if type_oppose is not None:
            con.execute(
                """
                DELETE FROM interactions
                WHERE utilisateur_id = ? AND tconst = ? AND type = ?
                """,
                (id_membre, tconst, type_oppose),
            )
            con.execute(
                """
                DELETE FROM interactions
                WHERE utilisateur_id = ? AND tconst = ? AND type = 'liste'
                """,
                (id_membre, tconst),
            )

        return True


def noter(
    id_membre: int,
    tconst: str,
    note: float | None,
    source: str = "",
) -> None:
    """Enregistre, remplace ou efface la note d'un membre pour un film.
    Enregistrer une note marque également le film comme vu.
    """
    with connexion() as con:
        if note is None:
            con.execute(
                """
                DELETE FROM interactions
                WHERE utilisateur_id = ? AND tconst = ? AND type = 'note'
                """,
                (id_membre, tconst),
            )
            return

        con.execute(
            """
            INSERT INTO interactions(utilisateur_id, tconst, type, valeur, source, date)
            VALUES(?, ?, ?, ?, ?, ?)
            ON CONFLICT(utilisateur_id, tconst, type) DO UPDATE SET
                valeur = excluded.valeur,
                date = excluded.date
            """,
            (id_membre, tconst, "note", float(note), source, maintenant()),
        )

        # Noter un film implique qu'il a été vu.
        con.execute(
            """
            INSERT OR IGNORE INTO interactions(utilisateur_id, tconst, type, valeur, source, date)
            VALUES(?, ?, ?, ?, ?, ?)
            """,
            (id_membre, tconst, "vu", None, source, maintenant()),
        )


def toutes_interactions() -> list[tuple[int, str, str, float | None, str]]:
    """Retourne toutes les interactions pour le filtrage collaboratif et les statistiques admin."""
    with connexion() as con:
        lignes = con.execute(
            """
            SELECT utilisateur_id, tconst, type, valeur, date
            FROM interactions
            """,
        )

        return [tuple(ligne) for ligne in lignes]


def version_communaute() -> str:
    """Construit une clé de cache à partir du nombre d'interactions
    et de leur identifiant maximal.
    """
    with connexion() as con:
        ligne = con.execute(
            """
            SELECT
                COUNT(*) AS nombre_interactions,
                COALESCE(MAX(id), 0) AS id_maximal
            FROM interactions
            """,
        ).fetchone()

    return f"{ligne['nombre_interactions']}-{ligne['id_maximal']}"
