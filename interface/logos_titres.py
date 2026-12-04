"""Logos « Ligne de fuite » des titres : nom de fichier (dans static/logos/) et dimensions d'origine.

Les dimensions servent à réserver la place de l'image avant son chargement (pas de saut du titre pendant le rerun).

Utilise     : —
Utilisé par : interface (mise_en_page)
"""
from __future__ import annotations

# clé courte -> (fichier, largeur px, hauteur px)
LOGOS = {
    "A": ("A_ailes-neon.png", 459, 292), "B": ("B_sillage-88.png", 458, 259), "C": ("C_bobine-vice.png", 411, 370),
    "D": ("D_radar.png", 285, 210), "E": ("E_double-projection.png", 312, 202), "F": ("F_palmares.png", 296, 217),
    "G": ("G_vhs.png", 327, 179), "H": ("H_pepite.png", 276, 213), "I": ("I_cocarde.png", 218, 238),
    "J": ("J_saga.png", 326, 198), "K": ("K_billet.png", 316, 176), "L": ("L_favori.png", 269, 223),
    "M": ("M_a-voir.png", 186, 234), "N": ("N_pas-pour-moi.png", 298, 203), "O": ("O_horloge.png", 250, 245),
    "P": ("P_pass-cine.png", 303, 219), "Q": ("Q_duo.png", 273, 235), "R": ("R_medaille.png", 227, 247),
    "S": ("S_console.png", 323, 223), "T": ("T_portrait.png", 244, 233), "U": ("U_cadenas.png", 235, 238),
    "V": ("V_carnet.png", 321, 218), "W": ("W_labo.png", 237, 233), "X": ("X_base.png", 224, 236),
    "Y": ("Y_convecteur.png", 281, 234), "Z": ("Z_clap.png", 270, 250), "AA": ("AA_arcade.png", 311, 234),
}
DOSSIER_URL = "app/static/logos/"  # même chemin de service statique que les polices et les avatars
