"""Son de démarrage de l'app (static/sons/FFTP_Theme.mp3) et interrupteur « Son ».

Un navigateur interdit tout son avant un premier geste : le thème se joue donc au premier clic ou à la première touche.
L'interrupteur « Son » du bandeau le coupe, ainsi que les sons du cadran temporel (interface/cadran.html).
Réactions : ❤️ ajouté → pizza.mp3 ; ❤️ retiré → Non_Salauds.mp3 ; 🤮 ajouté → pas_le_pied.mp3 (static/sons/).
Lancement du convecteur temporel : Bon-voyage-Attention-a-la-tete.mp3.
Le code est exécuté dans la fenêtre parente : un code resté dans l'iframe cesserait de répondre au premier changement de page.

Utilise     : —
Utilisé par : app
"""
from __future__ import annotations

from pathlib import Path

import streamlit.components.v1 as components

_DOSSIER_SONS = Path(__file__).resolve().parent.parent / "static" / "sons"


def version_sons() -> str:
    """Date du son le plus récent : ajoutée aux adresses des MP3 (`?v=…`) pour que le navigateur ne garde pas un ancien son en cache."""
    return str(int(max((p.stat().st_mtime for p in _DOSSIER_SONS.glob("*.mp3")), default=0)))


_JS = r"""<script>
(function(){
  var P = window.parent;
  var actif = __ACTIF__;
  var cadre = window.frameElement && window.frameElement.closest('[data-testid="stElementContainer"]');
  if (cadre) cadre.style.display = 'none';
  if (P.__fttpSon) {
    P.__fttpSon.actif = actif;
    if (!actif && P.__fttpSon.audio) P.__fttpSon.audio.pause();
    if (!actif && P.__fttpSon.clip) P.__fttpSon.clip.pause();
    return;
  }
  P.__fttpSon = {actif: actif, demarre: false, audio: null};
  P.eval('(' + installer.toString() + ')(window)');
  function installer(P){
    var S = P.__fttpSon;
    function jouer(fichier){
      if (!S.actif) return;
      if (S.clip) S.clip.pause();
      var c = new P.Audio(new P.URL('app/static/sons/' + fichier + '?v=__V__', P.location.href).href);
      c.volume = 0.9;
      S.clip = c;
      c.play().catch(function(){});
    }
    // lancement du convecteur temporel ; réactions des cartes et de la fiche : ❤️ ajouté, ❤️ retiré, 🤮 ajouté
    P.document.addEventListener('pointerdown', function(e){
      var b = e.target.closest && e.target.closest('button');
      if (!b) return;
      if (S.premierGeste && Date.now() - S.premierGeste < 80) return;  // le premier clic lance le thème
      var txt = b.textContent || '';
      if (txt.toLowerCase().indexOf('lancer le convecteur') >= 0) { jouer('Bon-voyage-Attention-a-la-tete.mp3'); return; }
      if (!b.closest('[class*="st-key-reac"]')) return;
      var actif = b.getAttribute('data-testid') === 'stBaseButton-primary';  // réaction déjà active
      if (txt.indexOf('❤') >= 0) jouer(actif ? 'Non_Salauds.mp3' : 'pizza.mp3');
      else if (txt.indexOf('🤮') >= 0 && !actif) jouer('pas_le_pied.mp3');
    }, true);
    function premier(){
      if (S.demarre) return;
      S.demarre = true;
      S.premierGeste = Date.now();
      P.document.removeEventListener('pointerdown', premier, true);
      P.document.removeEventListener('keydown', premier, true);
      if (!S.actif) return;
      var a = new P.Audio(new P.URL('app/static/sons/FFTP_Theme.mp3?v=__V__', P.location.href).href);
      a.volume = 0.6;
      S.audio = a;
      a.play().catch(function(){});
    }
    P.document.addEventListener('pointerdown', premier, true);
    P.document.addEventListener('keydown', premier, true);
  }
})();
</script>"""


def installer(actif: bool) -> None:
    """Installe (une fois par page) le son de démarrage ; met à jour l'état de l'interrupteur « Son »."""
    components.html(_JS.replace("__ACTIF__", "true" if actif else "false").replace("__V__", version_sons()), height=0)
