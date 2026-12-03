"""Fonctions de normalisation et de formatage de texte."""

import unicodedata
from datetime import datetime


def normaliser(s: str) -> str:
    """Normalise un texte pour faciliter les comparaisons (« Élan & Co » → « elan co »)."""
    s = s.casefold()
    s = s.replace("œ", "oe").replace("æ", "ae")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if unicodedata.combining(c) == 0)
    s = "".join(c if c.isalnum() else " " for c in s)
    return " ".join(s.split())


def format_entrees(n: int) -> str:
    """Formate un nombre d'entrées avec les unités k et M."""
    if n >= 1_000_000:
        valeur, unite = n / 1_000_000, "M"
    elif n >= 1_000:
        valeur, unite = n / 1_000, "k"
    else:
        return str(n)

    valeur = f"{valeur:.1f}".removesuffix(".0").replace(".", ",")
    return f"{valeur} {unite}"


def formater_annees(nombre_annees: int) -> str:
    """Formate un nombre strictement positif d'années."""
    return f"{nombre_annees} an{'s' if nombre_annees > 1 else ''}"


def date_fr(iso: str) -> str:
    """Formate une date ISO en JJ/MM/AAAA, sans composante horaire."""
    if not iso:
        return ""

    date = datetime.fromisoformat(iso)
    return date.strftime("%d/%m/%Y")


def nombre_fr(n: int) -> str:
    """Formate un entier avec une espace comme séparateur de milliers."""
    return f"{n:,}".replace(",", " ")
