"""Remontée en haut de page lors d'un changement d'écran (page, fiche film, retour), sans saut visible.

Principe : navigation.py pose le drapeau « _haut » ; au tout début du script, remonter_si_demande() le retire et
émet un composant sans hauteur qui remet le défilement à 0 (instantané) pendant que l'ancienne vue est encore
affichée. La nouvelle vue se dessine donc déjà en haut. Les relances simples (❤️, filtres…) ne remontent pas.

Utilise     : —
Utilisé par : app
"""
from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components

_JS = """<script>
(function(){
  var p = window.parent.document;
  var m = p.querySelector('[data-testid="stMain"]');
  if (m) { m.style.overflowAnchor = 'none'; m.scrollTo({top: 0, left: 0, behavior: 'instant'}); }
  var c = window.frameElement && window.frameElement.closest('[data-testid="stElementContainer"]');
  if (c) { c.style.display = 'none'; }
})();
</script><!-- %d -->"""


def remonter_si_demande() -> None:
    """Si une navigation vient d'avoir lieu, remonte en haut de page (une seule fois)."""
    ss = st.session_state
    if ss.pop("_haut", False):
        ss["_haut_n"] = ss.get("_haut_n", 0) + 1
        components.html(_JS % ss["_haut_n"], height=0)
    else:
        # toujours UN élément émis : sinon, au rerun qui suit une navigation, tout ce qui est dessous se décale d'un rang
        # et Streamlit recrée les onglets (retour à l'onglet 1) et le cadran temporel
        st.html('<span class="ft-css"></span>')
