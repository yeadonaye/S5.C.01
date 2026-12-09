from fastapi import APIRouter, Depends, Query

import recommendation.gestionUtilisateur as gu
from api_series.database import get_conn
from recherche.moteurDeRecherche import rechercher

router = APIRouter(tags=["Recherche"])


# GET /recherche?q=crash+avion+ile&limite=10
# Accessible à tout le monde (connecté ou non)
# Fonction synchrone : FastAPI l'exécute dans un thread, donc le
# serveur n'est pas bloqué pendant la requête SQL
@router.get("/recherche")
def recherche_series(
    q: str = Query(..., min_length=1, description="Un ou plusieurs mots-clés"),
    limite: int = Query(10, ge=1, le=50, description="Nombre maximum de résultats"),
    conn=Depends(get_conn),
):
    resultats = rechercher(q, limite)

    series = [
        {
            "idSerie": id_serie,
            "titre": titre,
            "titreAffichable": titreAffichable,
            "afficheURL": afficheURL,
            "nbMotsTrouves": nb_mots,
            "score": round(float(score), 4),
        }
        for id_serie, titre, titreAffichable, afficheURL, nb_mots, score in resultats
    ]

    # Une seule requête SQL pour toutes les notes moyennes
    gu.ajouter_notes_moyennes(conn, series)

    return {
        "requete": q,
        "nbResultats": len(series),
        "resultats": series,
    }