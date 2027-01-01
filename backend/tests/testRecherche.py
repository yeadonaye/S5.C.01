import pytest

from .conftest import en_liste

# requête -> séries acceptables. A compléter AVANT de regarder les résultats.
CAS_FR = {
    "avion crash île": {"lost"},
    "métamphétamine cancer chimie": {"breakingbad"},
    "prison évasion tatouage": {"prisonbreak"},
    "vampire tueuse lycée": {"buffy", "thevampirediaries"},
    "hôpital patient diagnostic": {"house", "greysanatomy", "scrubs",
                                   "privatepractice", "mental"},
    "extraterrestre fbi conspiration": {"xfiles", "fringe", "v"},
    "tueur sang police": {"dexter", "criminalminds"},
    "mafia famille psychiatre": {"thesopranos"},
    "publicité agence client": {"madmen"},
    "roi reine angleterre": {"thetudors", "merlin", "robinhood"},
    "démon frère chasseur": {"supernatural"},
    "sorcière magie soeurs": {"charmed"},
}

CAS_EN = {
    "plane crash island": {"lost"},
    "meth cancer chemistry": {"breakingbad"},
    "prison escape tattoo": {"prisonbreak"},
    "vampire slayer": {"buffy", "angel"},
    "tardis dalek": {"doctorwho", "torchwood"},
    "stargate wormhole": {"stargatesg1", "stargateatlantis", "stargateuniverse"},
    "cylon fleet": {"battlestargalactica", "caprica"},
    "terminator skynet": {"thesarahconnorchronicles"},
    "motorcycle club guns": {"sonsofanarchy"},
    "baltimore drugs wiretap": {"thewire"},
    "serial killer blood": {"dexter", "criminalminds"},
    "marijuana dealer mom": {"weeds"},
}


def chercher(client, q, limite=5):
    res = client.get("/recherche", params={"q": q, "limite": limite})
    assert res.status_code == 200, res.text
    return res.json()["resultats"]


def titres(resultats):
    return [r["titre"].lower() for r in resultats]


# FONCTIONNEMENT

@pytest.mark.parametrize("params", [
    {}, {"q": ""}, {"q": "avion", "limite": 0}, {"q": "avion", "limite": 51}])
def test_parametres_invalides(client, params):
    assert client.get("/recherche", params=params).status_code == 422


@pytest.mark.parametrize("q", ["zzqxwvkj", "!!! ???", "   "])
def test_aucun_resultat(client, q):
    assert chercher(client, q) == []


def test_injection_sql(client):
    chercher(client, "'; DROP TABLE Serie; --")
    assert en_liste(client.get("/series").json())


def test_limite_doublons_et_tri(client):
    resultats = chercher(client, "police doctor médecin love", limite=10)
    assert len(resultats) <= 10
    assert len(set(titres(resultats))) == len(resultats)
    cles = [(r["nbMotsTrouves"], r["score"]) for r in resultats]
    assert cles == sorted(cles, reverse=True)


def test_majuscules_et_ordre_des_mots(client):
    assert titres(chercher(client, "PLANE Island")) == \
        titres(chercher(client, "island plane"))


@pytest.mark.xfail(strict=True, reason="Limite connue : la recherche tient compte des accents")
def test_accents(client):
    assert titres(chercher(client, "île hôpital")) == \
        titres(chercher(client, "ile hopital"))


# QUALITE

def test_les_series_attendues_existent(series):
    connues = {s["titre"].lower() for s in series}
    attendues = set().union(*CAS_FR.values(), *CAS_EN.values())
    assert not attendues - connues


@pytest.mark.parametrize("langue, cas", [("FR", CAS_FR), ("EN", CAS_EN)])
def test_qualite(client, langue, cas):
    hit1 = hit5 = mrr = 0
    for requete, attendues in cas.items():
        trouves = titres(chercher(client, requete))
        rang = next((i for i, t in enumerate(trouves, 1) if t in attendues), None)
        hit1 += rang == 1
        hit5 += rang is not None
        mrr += 1 / rang if rang else 0
        print(f"{requete!r:40} rang={rang} -> {trouves}")

    n = len(cas)
    print(f"\n{langue}: Hit@1={hit1/n:.2f} Hit@5={hit5/n:.2f} MRR={mrr/n:.2f}")
    assert hit5 / n >= 0.5  # seuil de départ, à augmenter
