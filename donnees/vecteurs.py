"""V13 — Vecteurs des synopsis (Voyage-4-large) : lecture des deux fichiers de data/, contrôles, alignement.

Les vecteurs sont calculés hors de l'app (API Voyage). L'app lit seulement une matrice de nombres :
aucun modèle, aucun appel réseau. Tout écart (fichier absent, autre catalogue, autre modèle, fichier
altéré) renvoie None et un motif lisible : le catalogue repasse alors sur le TF-IDF de la V10.5.

Utilise     : config (catalogue, chemins)
Utilisé par : donnees (catalogue), etat (cache)
"""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path

import numpy as np

from config.catalogue import MANIFESTE_NOM, VECTEURS_ATTENDUS, VECTEURS_NOM
from config.chemins import DOSSIER_DATA


def empreinte(octets: bytes) -> str:
    """Empreinte SHA-256 (64 caractères hexadécimaux)."""
    return hashlib.sha256(octets).hexdigest()


def cle_cache(dossier: Path = DOSSIER_DATA) -> str:
    """Empreinte du manifeste (ou « absent ») : change dès que les vecteurs changent → catalogue relu."""
    chemin = dossier / MANIFESTE_NOM
    return empreinte(chemin.read_bytes()) if chemin.is_file() else "absent"


def charger(tconst: list[str], sha_catalogue: str, dossier: Path = DOSSIER_DATA) -> tuple[np.ndarray | None, str]:
    """Matrice (films × dimension, float32) dans l'ordre de `tconst`, recentrée puis normée, et un message.
    Renvoie (None, motif) au moindre écart : l'appelant utilise alors le TF-IDF."""
    npz_path, json_path = dossier / VECTEURS_NOM, dossier / MANIFESTE_NOM
    absents = [p.name for p in (npz_path, json_path) if not p.is_file()]
    if absents:
        return None, "fichier(s) absent(s) dans data/ : " + ", ".join(absents)
    try:
        carte = json.loads(json_path.read_text(encoding="utf-8"))
        octets = npz_path.read_bytes()
    except (OSError, UnicodeError, ValueError) as e:
        return None, f"lecture impossible ({e})"
    attendu = dict(VECTEURS_ATTENDUS, sha256_catalogue=sha_catalogue, sha256_vecteurs=empreinte(octets))
    ecarts = [f"{k} = {carte.get(k)!r} (attendu {v!r})" for k, v in attendu.items() if carte.get(k) != v]
    if ecarts:
        return None, "manifeste non conforme : " + " ; ".join(ecarts)
    try:
        with np.load(io.BytesIO(octets), allow_pickle=False) as f:
            ids, brut = f["tconst"].astype(str), f["vecteurs"]
    except (OSError, KeyError, ValueError) as e:
        return None, f"fichier .npz illisible ({e})"
    ligne = {t: k for k, t in enumerate(ids)}
    if len(ligne) != len(ids) or brut.shape != (len(ids), VECTEURS_ATTENDUS["dimension"]):
        return None, f"matrice mal formée (forme {brut.shape})"
    if len(ids) != len(tconst) or any(t not in ligne for t in tconst):
        return None, f"films différents du catalogue ({len(ids)} vecteurs pour {len(tconst)} films)"
    matrice = brut[[ligne[t] for t in tconst]].astype(np.float32)
    if not np.isfinite(matrice).all():
        return None, "valeurs non numériques dans la matrice"
    return recentrer(matrice), f"{carte['modele']} · {carte['texte']} · {carte['dimension']} dimensions · {len(ids)} films"


def recentrer(matrice: np.ndarray) -> np.ndarray:
    """Retire le vecteur moyen du catalogue puis norme chaque ligne (sur place).
    Pourquoi : tous les synopsis partagent un « fond commun » (ce sont tous des films) ; sans recentrage, deux
    films quelconques ont déjà un cosinus élevé et le critère « histoire » discrimine mal. Après : produit
    scalaire = cosinus, ≈ 0 pour deux histoires sans rapport, 1 pour un film avec lui-même."""
    matrice -= matrice.mean(axis=0, keepdims=True)
    matrice /= np.maximum(np.linalg.norm(matrice, axis=1, keepdims=True), 1e-12)
    return matrice
