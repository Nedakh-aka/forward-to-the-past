"""Réglages du moteur enregistrés par l'admin (table parametres) : lecture, écriture, date de modification.

Utilise     : donnees (base, journal)
Utilisé par : etat (cache), vues/admin (onglet_reglages)
"""
from __future__ import annotations

import json

from donnees.base import connexion, maintenant
from donnees.journal import journaliser


def lire_parametres(parametres_par_defaut: dict) -> dict:
    """Réglages du moteur enregistrés par l'admin, complétés par les valeurs par défaut."""
    with connexion() as con:
        ligne = con.execute("SELECT valeur FROM parametres WHERE cle = 'moteur'").fetchone()

    parametres = dict(parametres_par_defaut)
    if ligne is not None:
        parametres.update({
            cle: valeur
            for cle, valeur in json.loads(ligne["valeur"]).items()
            if cle in parametres_par_defaut
        })

    return parametres


def ecrire_parametres(parametres: dict) -> None:
    """Enregistre les réglages du moteur et journalise la modification."""
    with connexion() as con:
        con.execute(
            """
            INSERT INTO parametres(cle, valeur, maj)
            VALUES('moteur', ?, ?)
            ON CONFLICT(cle) DO UPDATE SET
                valeur = excluded.valeur,
                maj = excluded.maj
            """,
            (json.dumps(parametres), maintenant()),
        )

    journaliser(None, "admin_reglages", parametres)


def date_parametres() -> str | None:
    """Date du dernier enregistrement des réglages, ou None."""
    with connexion() as con:
        ligne = con.execute("SELECT maj FROM parametres WHERE cle = 'moteur'").fetchone()
    if ligne is None:
        return None

    return ligne["maj"]
