"""Contrôles du moteur avec les fichiers de la livraison V13, depuis la racine du projet."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from config.catalogue import CSV_NOM, MANIFESTE_NOM, VECTEURS_NOM
from config.chemins import DOSSIER_DATA
from config.reglages_moteur import PARAMS_DEFAUT
from donnees.catalogue import lire_catalogue
from donnees.vecteurs import charger
from moteur.profil_membre import profil_membre
from moteur.recommandation import pour_toi, similaires
from outils.calcul import ramener_entre_0_et_1


class LivraisonLarge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contenu = (DOSSIER_DATA / CSV_NOM).read_bytes()
        cls.cat = lire_catalogue(cls.contenu)
        cls.source = cls.cat.position["tt0088763"]  # Retour vers le futur

    def test_identite_de_la_matrice_livree(self):
        attendu = "14e95c70c6a71613ffc0bd8788fda9eb0acaa80d0fe3acaa21e7ac51c3b60361"
        self.assertEqual(hashlib.sha256((DOSSIER_DATA / VECTEURS_NOM).read_bytes()).hexdigest(), attendu)
        self.assertEqual(self.cat.mode_histoire, "voyage", self.cat.info_histoire)
        self.assertIn("voyage-4-large", self.cat.info_histoire)
        self.assertEqual(self.cat.vecteurs.shape, (7356, 2048))
        self.assertFalse(hasattr(self.cat, "tfidf"))
        np.testing.assert_allclose(np.linalg.norm(self.cat.vecteurs, axis=1), 1, atol=1e-4)

    def test_films_similaires_utilise_les_vecteurs_large(self):
        film = self.source
        brut = np.clip(self.cat.vecteurs @ self.cat.vecteurs[film], 0, 1)
        res = similaires(self.cat, film, PARAMS_DEFAUT)
        np.testing.assert_allclose(res.composantes["histoire"],
                                   ramener_entre_0_et_1(brut, exclure=film), atol=1e-5)
        self.verifier_liste(res, film)

    def test_pour_toi_utilise_le_film_aime(self):
        profil = profil_membre(self.cat, {}, {"like": {"tt0088763": 1}})
        res = pour_toi(self.cat, profil, PARAMS_DEFAUT)
        brut = np.clip(self.cat.vecteurs @ self.cat.vecteurs[self.source], 0, 1)
        brut[self.source] = 0
        np.testing.assert_allclose(res.composantes["histoire"], ramener_entre_0_et_1(brut), atol=1e-5)
        self.verifier_liste(res, self.source)

    def verifier_liste(self, res, source):
        self.assertEqual(len(res.indices), PARAMS_DEFAUT["nb_reco"])
        self.assertEqual(len(set(res.indices)), len(res.indices))
        self.assertNotIn(source, res.indices)
        self.assertTrue(all(0 <= j < self.cat.n for j in res.indices))

    def test_manifeste_nano_refuse(self):
        with tempfile.TemporaryDirectory() as temporaire:
            dossier = Path(temporaire)
            # Une charge utile minimale suffit pour vérifier le refus avant lecture du NPZ.
            blob = b"test"
            (dossier / VECTEURS_NOM).write_bytes(blob)
            carte = json.loads((DOSSIER_DATA / MANIFESTE_NOM).read_text(encoding="utf-8"))
            carte.update(modele="voyageai/voyage-4-nano", sha256_vecteurs=hashlib.sha256(blob).hexdigest())
            (dossier / MANIFESTE_NOM).write_text(json.dumps(carte), encoding="utf-8")
            matrice, motif = charger(self.cat.df.tconst.tolist(), carte["sha256_catalogue"], dossier)
            self.assertIsNone(matrice)
            self.assertIn("modele", motif)

    def test_repli_identifie_si_vecteurs_absents(self):
        with tempfile.TemporaryDirectory() as temporaire:
            cat = lire_catalogue(self.contenu, Path(temporaire))
            self.assertEqual(cat.mode_histoire, "tfidf")
            self.assertIn("absent", cat.info_histoire)
