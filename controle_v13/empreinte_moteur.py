"""Empreinte des recommandations « Tu as aimé X ? » sur 200 films (réglages d'usine) — sortie JSON.
Usage : python empreinte_moteur.py <dossier du code>   (V10.5 ou V13)
FTTP_SANS_VECTEURS=<dossier vide> force la V13 à chercher ses vecteurs là (→ repli TF-IDF)."""
import inspect
import json
import os
import sys
from pathlib import Path

code = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(code))
from config.reglages_moteur import PARAMS_DEFAUT  # noqa: E402
from donnees.catalogue import lire_catalogue  # noqa: E402
from moteur.recommandation import similaires  # noqa: E402

contenu = (code / "data" / "Catalogue_CNC_VF.csv").read_bytes()
if "dossier_vecteurs" in inspect.signature(lire_catalogue).parameters:
    cat = lire_catalogue(contenu, Path(os.environ["FTTP_SANS_VECTEURS"]))
    assert cat.mode_histoire == "tfidf"
else:
    cat = lire_catalogue(contenu)
# Réglages d'usine, mais communauté à 0 (pas de base de membres ici) et une variante de diversité forte
params = dict(PARAMS_DEFAUT)
out = {}
for i in range(0, cat.n, cat.n // 200):
    for nom, p in (("usine", params), ("diversite9", dict(params, diversite=9.0))):
        res = similaires(cat, i, p)
        out[f"{cat.df.tconst[i]}|{nom}"] = [cat.df.tconst[j] for j in res.indices]
print(json.dumps(out))
