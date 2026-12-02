"""Chargement, préparation et indexation du catalogue de films."""
from __future__ import annotations

import io
import math
from collections import defaultdict

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from config.catalogue import COLONNES_REQUISES
from outils.calcul import rang_percentile
from outils.texte import normaliser


def _decouper_cellule(s: str) -> tuple[str, ...]:
    """Découpe une cellule du CSV en un tuple de valeurs séparées par « | »."""
    return tuple(v for v in s.split(" | ") if v)


def _construire_index_personnes(
    roles: list[tuple[str, ...]]
) -> tuple[dict[str, np.ndarray], np.ndarray]:
    """Indexe les films par personne et compte les personnes par film."""
    index = defaultdict(list)

    for position, personnes in enumerate(roles):
        for identifiant in personnes:
            index[identifiant].append(position)

    index_films = {
        identifiant: np.asarray(films)
        for identifiant, films in index.items()
    }

    tailles = np.array([len(personnes) for personnes in roles])

    return index_films, tailles


class Catalogue:
    """Le catalogue en mémoire : le tableau des films et, pour le moteur, des colonnes prêtes au calcul
    (années, durées, popularité, index des acteurs et réalisateurs, résumés vectorisés…).
    Un film est désigné par sa position j (0 à n − 1) ; `position[tconst]` donne j.
    """

    def __init__(self, df: pd.DataFrame):
        """Initialise le catalogue et prépare ses structures de calcul et de recherche."""
        self.df = df.sort_values("tconst", kind="stable").reset_index(drop=True)
        self.n = len(self.df)
        self.position = {t: i for i, t in enumerate(self.df["tconst"])}

        self._initialiser_colonnes()
        self._initialiser_genres()
        self._calculer_popularite()
        self._calculer_qualite()
        self._indexer_personnes()
        self._calculer_poids_acteurs()
        self._vectoriser_resumes()
        self._indexer_recherche()


    def _initialiser_colonnes(self) -> None:
        """Prépare les tableaux utilisés par le moteur de recommandation."""
        df = self.df

        self.annee = df["annee"].to_numpy()
        self.duree = df["duree"].to_numpy()
        self.decennie = self.annee // 10 * 10
        self.note = df["note"].to_numpy()
        self.votes = df["votes"].to_numpy()
        self.entrees = df["entrees"].to_numpy()
        self.fr = df["fr"].to_numpy()
        self.saga = np.array([normaliser(s) for s in df["saga"]], dtype=object)


    def _initialiser_genres(self) -> None:
        """Encode les genres par des entiers (-1 pour un genre absent)."""
        self.genres = sorted(g for g in self.df["genre"].unique() if g)
        codes = {g: k for k, g in enumerate(self.genres)}
        codes[""] = -1
        self.genre_code = self.df["genre"].map(codes).to_numpy(dtype=int)


    def _calculer_popularite(self) -> None:
        """Calcule le rang percentile des entrées en France."""
        self.pop = rang_percentile(self.entrees)


    def _calculer_qualite(self) -> None:
        """Calcule le rang percentile des notes pondérées par le nombre de votes."""
        moyenne = np.nanmean(self.note)
        votes_reference = np.percentile(self.votes, 60)

        if votes_reference <= 0:
            raise ValueError("Le 60e percentile des votes doit être strictement positif.")

        notes = np.where(np.isnan(self.note), moyenne, self.note)
        denominateur = self.votes + votes_reference

        notes_ponderees = (
            (self.votes / denominateur) * notes
            + (votes_reference / denominateur) * moyenne
        )

        self.qualite = rang_percentile(notes_ponderees)


    def _indexer_personnes(self) -> None:
        """Construit les index des acteurs et réalisateurs et associe leurs noms."""
        df = self.df

        self.acteurs = list(df["acteurs_ids"])
        self.real = list(df["real_ids"])
        self.noms: dict[str, str] = {}

        for ids, noms in zip(
            self.acteurs + self.real,
            list(df["acteurs_noms"]) + list(df["real_noms"]),
        ):
            for identifiant, nom in zip(ids, noms):
                self.noms.setdefault(identifiant, nom)

        self.index_acteurs, self.tailles_acteurs = _construire_index_personnes(self.acteurs)
        self.index_real, self.tailles_real = _construire_index_personnes(self.real)


    def _calculer_poids_acteurs(self) -> None:
        """Pondère les acteurs selon leur rareté dans le catalogue."""
        normalisation = math.log((self.n + 1) / 2)
        self.poids_acteur = {}

        for identifiant, films in self.index_acteurs.items():
            nombre_films = len(films)
            rarete = math.log((self.n + 1) / (nombre_films + 1))
            poids = rarete / normalisation

            self.poids_acteur[identifiant] = poids


    def _vectoriser_resumes(self) -> None:
        """Construit la matrice TF-IDF et le vocabulaire des résumés."""
        self.vectoriseur = TfidfVectorizer(
            stop_words="english",
            min_df=2,
            max_df=0.35,
            sublinear_tf=True,
            token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]{2,}\b",
        )

        self.tfidf = self.vectoriseur.fit_transform(self.df["resume"]).astype(np.float32)

        self.vocab = self.vectoriseur.get_feature_names_out()


    def _indexer_recherche(self) -> None:
        """Construit les index de recherche par titre et par nom de personne."""

        self.alias = []
        self.index_titres = defaultdict(set)
        self.index_personnes = defaultdict(set)

        for position, (titre, original) in enumerate(zip(self.df["titre"], self.df["original"])):
            alias = {normaliser(titre), normaliser(original)}
            alias.discard("")

            self.alias.append(alias)

            for titre_normalise in alias:
                self.index_titres[titre_normalise].add(position)

        for position, (acteurs, realisateurs) in enumerate(zip(self.acteurs, self.real)):
            for identifiant in acteurs + realisateurs:
                nom_normalise = normaliser(self.noms[identifiant])
                self.index_personnes[nom_normalise].add(position)

        self.par_popularite = np.argsort(-self.votes, kind="stable")


    # -------------------------------------------------------------- accès
    def film(self, position: int) -> dict:
        """Retourne les informations d'un film à partir de sa position."""
        return self.df.iloc[position].to_dict()


    def chercher(self, texte: str, limite: int | None = 60) -> list[int]:
        """Recherche les films par titre ou nom de personne, par ordre de pertinence."""
        requete = normaliser(texte)

        if not requete:
            return []

        titres_exacts = self.index_titres.get(requete, set())
        titres_debut = set()
        titres_partiels = set()
        personnes = set()

        for position, alias in enumerate(self.alias):
            if position in titres_exacts:
                continue

            if any(titre.startswith(requete) for titre in alias):
                titres_debut.add(position)

            elif any(requete in titre for titre in alias):
                titres_partiels.add(position)

        if len(requete) >= 3:
            for nom, films in self.index_personnes.items():
                if requete in nom:
                    personnes.update(films)

        personnes -= titres_exacts | titres_debut | titres_partiels

        rang_votes = {
            int(position): rang
            for rang, position in enumerate(self.par_popularite)
        }

        resultats = []

        for groupe in (titres_exacts, titres_debut, titres_partiels, personnes):
            resultats.extend(sorted(groupe, key=lambda position: rang_votes[position]))

        return resultats[:limite] if limite else resultats


    def sim_resume(self, position: int) -> np.ndarray:
        """Calcule la similarité entre le résumé d'un film et ceux du catalogue."""
        vecteur = self.tfidf[position].T
        similarites = self.tfidf @ vecteur

        return similarites.toarray().ravel()


    def termes_communs(
        self,
        position_a: int,
        position_b: int,
        nombre_termes: int = 2,
    ) -> list[str]:
        """Retourne les termes contribuant le plus à la similarité entre deux résumés."""
        contributions = self.tfidf[position_a].multiply(self.tfidf[position_b]).tocoo()

        ordre = np.argsort(-contributions.data)
        meilleures_positions = ordre[:nombre_termes]

        indices_vocabulaire = contributions.col[meilleures_positions]

        return self.vocab[indices_vocabulaire].tolist()


def lire_catalogue(contenu: bytes) -> Catalogue:
    """Construit un catalogue à partir du contenu d'un fichier CSV."""

    df = pd.read_csv(
        io.BytesIO(contenu),
        encoding="utf-8-sig",
        dtype="string",
        keep_default_na=False,
        na_values=[""],
    )

    _valider_structure(df)

    sortie = _preparer_colonnes(df)

    _valider_donnees(sortie)

    sortie = sortie.astype({
        "tmdb_id": int,
        "annee": int,
        "duree": int,
        "entrees": int,
        "votes": int,
        "note": float,
        "fr": bool,
    })

    return Catalogue(sortie)


def _valider_structure(df: pd.DataFrame) -> None:
    """Vérifie la structure du catalogue et l'intégrité des identifiants IMDb."""
    colonnes_manquantes = set(COLONNES_REQUISES) - set(df.columns)

    if colonnes_manquantes:
        raise ValueError(f"Colonnes manquantes : {', '.join(sorted(colonnes_manquantes))}")

    if len(df) < 2:
        raise ValueError("Le catalogue doit contenir au moins deux films.")

    if df["tconst"].isna().any():
        raise ValueError("Identifiants IMDb manquants.")

    if df["tconst"].duplicated().any():
        raise ValueError("Identifiants IMDb dupliqués.")
    

def _preparer_colonnes(df: pd.DataFrame) -> pd.DataFrame:
    """Prépare et type les colonnes utilisées par le catalogue."""

    resume = df["overview"].fillna("")
    resume_fr = df["overview_fr"].fillna("").str.strip()
    source_fr = df["source_fr"].fillna("").str.strip()

    return pd.DataFrame({
        "tconst": df["tconst"],
        "tmdb_id": pd.to_numeric(df["tmdb_id"]).fillna(0),
        "titre": df["titre_affiche"],
        "original": df["originalTitle"].fillna(""),
        "annee": pd.to_numeric(df["startYear"]),
        "duree": pd.to_numeric(df["runtimeMinutes"]),
        "genre": df["genre_source"].fillna("").replace({
            "Aventure - action": "Aventure - Action"
        }),
        "langue": df["original_language"].fillna(""),
        "origine": df["origine_production"],
        "pays": df["production_countries"].fillna(""),
        "fr": df["film_francais"].map({
            "True": True,
            "False": False
        }),
        "entrees": pd.to_numeric(df["entrees_france"]),
        "saga": df["saga"].fillna(""),
        "note": pd.to_numeric(df["averageRating"]),
        "votes": pd.to_numeric(df["numVotes"]).fillna(0),
        "resume": resume,
        "resume_fr": resume_fr.where(resume_fr != "", resume),
        "source_fr": source_fr.where(resume_fr != "", ""),
        "affiche": df["poster_path"].fillna(""),
        "acteurs_ids": df["acteurs_nconst"].fillna("").map(_decouper_cellule),
        "acteurs_noms": df["acteurs_principaux"].fillna("").map(_decouper_cellule),
        "real_ids": df["realisateurs_nconst"].fillna("").map(_decouper_cellule),
        "real_noms": df["realisateurs"].fillna("").map(_decouper_cellule),
    })


def _valider_entier(serie: pd.Series, minimum: int) -> None:
    """Vérifie que les valeurs sont des entiers finis supérieurs ou égaux au minimum."""
    if serie.isna().any():
        raise ValueError(f"{serie.name} : valeurs manquantes.")

    if not np.isfinite(serie).all():
        raise ValueError(f"{serie.name} : valeurs non finies.")

    if (serie % 1 != 0).any():
        raise ValueError(f"{serie.name} : valeurs non entières.")

    if (serie < minimum).any():
        raise ValueError(f"{serie.name} : valeurs inférieures à {minimum}.")


def _valider_donnees(df: pd.DataFrame) -> None:
    """Vérifie la conformité des données préparées."""

    _valider_entier(df["tmdb_id"], minimum=0)
    _valider_entier(df["annee"], minimum=1)
    _valider_entier(df["duree"], minimum=1)
    _valider_entier(df["entrees"], minimum=0)
    _valider_entier(df["votes"], minimum=0)

    notes = df["note"].dropna()

    if notes.empty:
        raise ValueError("Le catalogue ne contient aucune note IMDb.")

    if not notes.between(1, 10).all():
        raise ValueError("note : valeurs hors de l'intervalle [1, 10].")

    if df["titre"].isna().any():
        raise ValueError("Titres de films manquants.")

    if df["origine"].isna().any():
        raise ValueError("Origines de production manquantes.")

    if df["fr"].isna().any():
        raise ValueError("Indicateurs de production française invalides.")

    for colonne_ids, colonne_noms in (
        ("acteurs_ids", "acteurs_noms"),
        ("real_ids", "real_noms"),
    ):
        if (df[colonne_ids].map(len) != df[colonne_noms].map(len)).any():
            raise ValueError(
                f"Incohérence entre {colonne_ids} et {colonne_noms}."
            )