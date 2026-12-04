"""Contrôles V13 (pytest) : branchement des vecteurs Voyage-4-large et repli TF-IDF.

Lancer depuis la racine du projet :  python -m pytest controle_v13 -q
- Maquette : vecteurs factices au format exact du fichier réel (tconst + float16, manifeste complet).
- Vrais vecteurs : testés seulement s'ils sont présents dans data/.
- Code V10.5 : si FTTP_V10_5=<dossier du code V10.5>, le repli TF-IDF doit donner EXACTEMENT les mêmes
  recommandations que la V10.5.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))

from config.catalogue import CSV_NOM, MANIFESTE_NOM, VECTEURS_ATTENDUS, VECTEURS_NOM  # noqa: E402
from config.reglages_moteur import PARAMS_DEFAUT  # noqa: E402
from donnees.catalogue import lire_catalogue  # noqa: E402
from moteur.recommandation import similaires  # noqa: E402

CSV = RACINE / "data" / CSV_NOM
SHA_CATALOGUE = "27d81337e926003f504b63b87a579685c059a7f91282cc3071ff6876d0a2555f"


@pytest.fixture(scope="session")
def contenu():
    octets = CSV.read_bytes()
    assert hashlib.sha256(octets).hexdigest() == SHA_CATALOGUE, "Catalogue V10.5 modifié"
    return octets


def ecrire_maquette(dossier: Path, contenu: bytes, graine: int = 7, **surcharge) -> Path:
    """Vecteurs factices dans `dossier` : ordre des tconst MÉLANGÉ (teste l'alignement), float16 normés."""
    import pandas as pd
    import io
    ids = pd.read_csv(io.BytesIO(contenu), usecols=["tconst"], dtype=str)["tconst"].to_numpy(dtype=str)
    rng = np.random.default_rng(graine)
    ids = ids[rng.permutation(len(ids))]
    a = rng.standard_normal((len(ids), VECTEURS_ATTENDUS["dimension"])).astype(np.float32)
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    dossier.mkdir(parents=True, exist_ok=True)
    np.savez(dossier / VECTEURS_NOM, tconst=ids, vecteurs=a.astype(np.float16))
    carte = dict(VECTEURS_ATTENDUS, nb_films=len(ids), sha256_catalogue=hashlib.sha256(contenu).hexdigest(),
                 sha256_vecteurs=hashlib.sha256((dossier / VECTEURS_NOM).read_bytes()).hexdigest())
    carte.update(surcharge)
    (dossier / MANIFESTE_NOM).write_text(json.dumps(carte), encoding="utf-8")
    return dossier


def test_maquette_mode_voyage(tmp_path, contenu):
    cat = lire_catalogue(contenu, ecrire_maquette(tmp_path, contenu))
    assert cat.mode_histoire == "voyage", cat.info_histoire
    assert not hasattr(cat, "tfidf")                              # pas de TF-IDF calculé pour rien
    assert cat.vecteurs.shape == (cat.n, 2048) and cat.vecteurs.dtype == np.float32
    assert np.allclose(np.linalg.norm(cat.vecteurs, axis=1), 1, atol=1e-4)
    assert np.isfinite(cat.echelle) and cat.echelle > 0
    s = cat.sim_resume(0)
    assert s.shape == (cat.n,) and s.min() >= 0 and s.max() <= 1 and abs(s[0] - 1) < 1e-3
    assert np.allclose(cat.ressemblance([3, 5], [5, 9]), cat.ressemblance([3, 5])[:, [5, 9]], atol=1e-6)


def test_alignement_tconst(tmp_path, contenu):
    """Deux fichiers avec les mêmes vecteurs rangés dans deux ordres différents → même catalogue."""
    a = lire_catalogue(contenu, ecrire_maquette(tmp_path / "a", contenu, graine=1))
    with np.load(tmp_path / "a" / VECTEURS_NOM) as f:
        ids, v = f["tconst"], f["vecteurs"]
    ordre = np.argsort(ids)
    (tmp_path / "b").mkdir()
    np.savez(tmp_path / "b" / VECTEURS_NOM, tconst=ids[ordre], vecteurs=v[ordre])
    carte = json.loads((tmp_path / "a" / MANIFESTE_NOM).read_text())
    carte["sha256_vecteurs"] = hashlib.sha256((tmp_path / "b" / VECTEURS_NOM).read_bytes()).hexdigest()
    (tmp_path / "b" / MANIFESTE_NOM).write_text(json.dumps(carte))
    b = lire_catalogue(contenu, tmp_path / "b")
    assert b.mode_histoire == "voyage"
    assert np.array_equal(a.vecteurs, b.vecteurs)


@pytest.mark.parametrize("surcharge, motif", [
    ({"modele": "voyageai/voyage-4-nano"}, "modele"),
    ({"sha256_corpus": "0" * 64}, "sha256_corpus"),
    ({"texte": "overview"}, "texte"),
    ({"dimension": 1024}, "dimension"),
    ({"revision": "autre"}, "revision"),
    ({"sha256_catalogue": "0" * 64}, "sha256_catalogue"),
    ({"sha256_vecteurs": "0" * 64}, "sha256_vecteurs"),
])
def test_manifeste_non_conforme_repli_tfidf(tmp_path, contenu, surcharge, motif):
    cat = lire_catalogue(contenu, ecrire_maquette(tmp_path, contenu, **surcharge))
    assert cat.mode_histoire == "tfidf" and motif in cat.info_histoire


def test_fichiers_absents_repli_tfidf(tmp_path, contenu):
    cat = lire_catalogue(contenu, tmp_path)
    assert cat.mode_histoire == "tfidf" and "absent" in cat.info_histoire and cat.echelle == 1.0


def test_moteur_complet_mode_voyage(tmp_path, contenu):
    cat = lire_catalogue(contenu, ecrire_maquette(tmp_path, contenu))
    for i in (0, 100, 4000, cat.n - 1):
        res = similaires(cat, i, PARAMS_DEFAUT)
        assert len(res.indices) == PARAMS_DEFAUT["nb_reco"] and i not in res.indices
        assert len(set(res.indices)) == len(res.indices)
        assert all(0 <= res.composantes["histoire"][j] <= 1 for j in res.indices)


def test_mots_cles_communs(tmp_path, contenu):
    cat = lire_catalogue(contenu, ecrire_maquette(tmp_path, contenu))
    assert cat.mode_histoire == "voyage"
    for i in range(50):
        j = (i * 37 + 11) % cat.n
        for m in cat.termes_communs(i, j):
            assert m in cat.mots_cles[i] and m in cat.mots_cles[j]


@pytest.mark.skipif(not (RACINE / "data" / VECTEURS_NOM).is_file(), reason="vrais vecteurs absents de data/")
def test_vrais_vecteurs(contenu):
    cat = lire_catalogue(contenu)
    assert cat.mode_histoire == "voyage", cat.info_histoire
    res = similaires(cat, cat.position["tt0088763"], PARAMS_DEFAUT)  # Retour vers le futur
    assert len(res.indices) == PARAMS_DEFAUT["nb_reco"]


V10_5 = os.environ.get("FTTP_V10_5", "")


@pytest.mark.skipif(not V10_5, reason="FTTP_V10_5 non défini (dossier du code V10.5)")
def test_repli_identique_v10_5(tmp_path):
    """Sans vecteurs, la V13 doit recommander exactement comme la V10.5 (mode film et mode membre)."""
    script = Path(__file__).with_name("empreinte_moteur.py")
    vide = tmp_path / "vide"
    vide.mkdir()
    sortie = {}
    for nom, code in (("v10_5", V10_5), ("v13", str(RACINE))):
        env = dict(os.environ, PYTHONHASHSEED="0", FTTP_SANS_VECTEURS=str(vide))
        r = subprocess.run([sys.executable, str(script), code], capture_output=True, text=True, env=env, cwd=tmp_path)
        assert r.returncode == 0, r.stderr
        sortie[nom] = json.loads(r.stdout)
    assert sortie["v10_5"] == sortie["v13"]
