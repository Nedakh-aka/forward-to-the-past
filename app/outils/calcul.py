"""Fonctions de calcul numérique pour la proximité, la normalisation et les rangs percentiles."""

import numpy as np
from scipy.stats import rankdata


def proximite(valeurs: np.ndarray, ref: float, ecart_max: float) -> np.ndarray:
    """Calcule une proximité linéaire entre 0 et 1 pour un écart maximal strictement positif."""
    return np.maximum(0, 1 - np.abs(valeurs - ref) / ecart_max)


def normaliser_par_maximum(x: np.ndarray, exclure: int | np.ndarray | None = None) -> np.ndarray:
    """Normalise des valeurs non négatives par leur maximum après mise à zéro des positions exclues."""
    valeurs = x.astype(float)
    if exclure is not None:
        valeurs[exclure] = 0
    maximum = valeurs.max() if len(valeurs) else 0
    return valeurs / maximum if maximum > 0 else valeurs


def normaliser_par_somme(x: np.ndarray) -> np.ndarray:
    """Normalise un tableau de valeurs positives ou nulles pour obtenir
    une somme égale à 1. Un tableau de somme nulle reste inchangé.
    """
    total = x.sum()
    return x / total if total > 0 else x


def rang_percentile(x: np.ndarray) -> np.ndarray:
    """Calcule les rangs percentiles, avec attribution du rang moyen aux ex æquo."""
    return rankdata(x, method="average") / len(x)
