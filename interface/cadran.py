"""Cadran temporel (circuits DeLorean) : saisie de l'année de destination dans 88 MPH › Destination année.

Le composant est le HTML fourni (interface/cadran.html), à l'identique : afficheurs LED rouge (destination) et vert (heure
présente), touches DTMF, buzzer d'erreur, séquence de verrouillage, extraits vocaux. Seuls changent : polices locales,
bornes d'années du catalogue, interrupteur « Son » de l'app, et un pont qui renvoie l'année validée à Streamlit
(champ caché `dest_pont`, voir vues/machine.py).

Utilise     : —
Utilisé par : vues (machine)
"""
from __future__ import annotations

from pathlib import Path

import streamlit.components.v1 as components

from interface.sons import version_sons

_MODELE = (Path(__file__).resolve().parent / "cadran.html").read_text(encoding="utf-8")


def afficher(annee_min: int, annee_max: int) -> None:
    """Affiche le cadran. Le HTML ne dépend d'aucun état de session : l'iframe garde ses afficheurs d'un rerun à l'autre."""
    html = _MODELE.replace("__MIN__", str(annee_min)).replace("__MAX__", str(annee_max)).replace("__V__", version_sons())
    components.html(html, height=380)
