"""Génération des explications des recommandations.

Traduit les contributions des critères en messages lisibles
et sélectionne les explications les plus pertinentes,
en donnant la priorité à l'appartenance à une même saga.
"""
from __future__ import annotations
from typing import Literal

import math

from config.reglages_moteur import SEUIL_CONTRIBUTION_EXPLICATION
from donnees.catalogue import Catalogue
from moteur.recommandation import Resultat
from outils.texte import format_entrees, formater_annees


def pourquoi(
    catalogue: Catalogue,
    resultat: Resultat,
    position: int,
    nombre_max_raisons: int,
) -> list[str]:
    """Génère les explications d'une recommandation par contribution décroissante,
    en donnant la priorité à l'appartenance à une même saga.
    """
    raisons = []

    if resultat.mode == "film":
        saga_source = catalogue.saga[resultat.source]

        if saga_source and catalogue.saga[position] == saga_source:
            raisons.append(f"🔗 Autre volet de la saga {catalogue.df["saga"].iloc[position]}")

    contributions = resultat.contributions(position)

    criteres_retenus = (
        critere
        for critere, contribution in contributions.items()
        if contribution > SEUIL_CONTRIBUTION_EXPLICATION
    )

    criteres_tries = sorted(
        criteres_retenus,
        key=lambda critere: (contributions[critere], critere),
        reverse=True,
    )

    for critere in criteres_tries:
        raison = _raison(catalogue, resultat, position, critere)
        if raison and raison not in raisons:
            raisons.append(raison)

        if len(raisons) >= nombre_max_raisons:
            break

    return raisons or ["🎞️ Une proposition pour élargir tes horizons"]


def _raison(
    catalogue: Catalogue,
    resultat: Resultat,
    position: int,
    critere: str,
) -> str | None:
    """Génère une explication pour le critère indiqué."""
    match critere:
        case "genre":
            return _phrase_genre(
                genre=catalogue.df["genre"].iloc[position],
                mode=resultat.mode,
            )
        case "epoque":
            annee_source = (
                catalogue.annee[resultat.source]
                if resultat.source is not None
                else None
            )

            return _phrase_epoque(
                annee=catalogue.annee[position],
                annee_source=annee_source,
            )
        case "duree":
            return _phrase_duree(
                duree=catalogue.duree[position],
                mode=resultat.mode,
            )
        case "histoire":
            return _phrase_histoire(catalogue, resultat, position)
        case "casting":
            return _phrase_casting(catalogue, resultat, position)
        case "realisation":
            return _phrase_realisation(catalogue, resultat, position)
        case "communaute":
            return _phrase_communaute(resultat.mode)
        case "qualite":
            return _phrase_qualite(catalogue.note[position])
        case "popularite":
            return _phrase_popularite(catalogue.entrees[position])
        case "francais":
            return _phrase_francais()
        case _:
            return None


def _phrase_genre(genre: str, mode: Literal["film", "membre"]) -> str:
    """Formate une explication liée au genre selon le mode de recommandation."""
    if mode == "film":
        return f"🎭 Même genre : {genre}"

    return f"🎭 Tu aimes : {genre}"


def _phrase_epoque(annee: int, annee_source: int | None) -> str:
    """Formate une explication liée à l'époque du film."""
    if annee_source is None:
        decennie = annee // 10 * 10
        return f"📅 Tes années {str(decennie)[2:]}"

    ecart = abs(annee - annee_source)
    if ecart == 0:
        return "📅 Sorti la même année"

    return f"📅 {formater_annees(ecart)} d'écart ({annee})"


def _phrase_duree(duree: int, mode: Literal["film", "membre"]) -> str:
    """Formate une explication liée à la durée selon le mode de recommandation."""
    if mode == "film":
        return f"⏳ Durée proche ({duree} min)"

    return f"⏳ Format qui te va ({duree} min)"


def _phrase_histoire(
    catalogue: Catalogue,
    resultat: Resultat,
    position: int,
) -> str | None:
    """Formate une explication liée à la similarité des synopsis."""
    if resultat.mode == "film":
        mots_communs = catalogue.termes_communs(resultat.source, position)

        if mots_communs:
            return f"📖 Histoire proche ({', '.join(mots_communs)})"

        return "📖 Histoire proche"

    graine_histoire = resultat.contexte.get("graine_histoire")

    if graine_histoire is None:
        return None

    position_reference = graine_histoire[position]
    titre_reference = catalogue.df["titre"].iloc[position_reference]

    return f"📖 Proche de « {titre_reference} »"


def _phrase_casting(
    catalogue: Catalogue,
    resultat: Resultat,
    position: int,
) -> str | None:
    """Formate une explication liée aux acteurs communs
    ou appréciés par le membre.
    """
    if resultat.mode == "film":
        acteurs_source = set(catalogue.acteurs[resultat.source])
        acteurs_communs = (
            acteur
            for acteur in dict.fromkeys(catalogue.acteurs[position])
            if acteur in acteurs_source
        )
        acteurs_tries = sorted(
            acteurs_communs,
            reverse=True,
            key=lambda acteur: catalogue.poids_acteur[acteur],
        )

        noms = [catalogue.noms[acteur] for acteur in acteurs_tries[:2]]

        if not noms:
            return None

        return f"🌟 Avec {' et '.join(noms)}"

    poids_acteurs_membre = resultat.contexte["poids_act"]
    acteurs_apprecies = (
        acteur
        for acteur in catalogue.acteurs[position]
        if acteur in poids_acteurs_membre
    )

    meilleur_acteur = max(
        acteurs_apprecies,
        key=lambda acteur: poids_acteurs_membre[acteur],
        default=None,
    )

    if meilleur_acteur is None:
        return None

    nom_acteur = catalogue.noms[meilleur_acteur]

    return f"🌟 Avec {nom_acteur}, que tu apprécies"


def _phrase_realisation(
    catalogue: Catalogue,
    resultat: Resultat,
    position: int,
) -> str | None:
    """Formate une explication liée au réalisateur commun ou apprécié par le membre."""
    if resultat.mode == "film":
        realisateurs_reference = set(catalogue.real[resultat.source])
    else:
        realisateurs_reference = resultat.contexte["poids_real"]

    for realisateur in catalogue.real[position]:
        if realisateur not in realisateurs_reference:
            continue

        nom = catalogue.noms[realisateur]
        if resultat.mode == "film":
            return f"🎬 Réalisé par {nom}"
        else:
            return f"🎬 Réalisé par {nom}, que tu aimes"

    return None


def _phrase_communaute(mode: Literal["film", "membre"]) -> str:
    """Formate une explication liée aux préférences des membres aux goûts similaires."""
    if mode == "film":
        return "👥 Ceux qui ont aimé ce film l'adorent aussi"

    return "👥 Adoré par des membres qui ont tes goûts"


def _phrase_qualite(note: float) -> str | None:
    """Formate une explication liée à la note IMDb du film, si elle est connue."""
    if math.isnan(note):
        return None

    return f"⭐ Très bien noté ({note:.1f}/10)".replace(".", ",")


def _phrase_popularite(entrees: int) -> str:
    """Formate une explication liée au nombre d'entrées en salles en France."""
    return f"🎟️ Carton en salles ({format_entrees(entrees)} entrées)"


def _phrase_francais() -> str:
    """Formate une explication liée à l'origine française du film."""
    return "🇫🇷 Cinéma français"
