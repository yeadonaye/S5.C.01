import pytest

# nom -> (séries aimées, séries qu'on espère voir recommandées)
PROFILS = {
    "science-fiction": (
        ["stargatesg1", "stargateatlantis", "battlestargalactica"],
        {"stargateuniverse", "caprica", "doctorwho", "torchwood", "fringe",
         "xfiles", "eureka", "sanctuary"}),
    "médical": (
        ["house", "greysanatomy"],
        {"scrubs", "privatepractice", "mental"}),
    "surnaturel": (
        ["buffy", "angel"],
        {"charmed", "supernatural", "trueblood", "thevampirediaries",
         "moonlight", "bloodties", "demons"}),
    "policier": (
        ["ncis", "criminalminds"],
        {"ncislosangeles", "coldcase", "thementalist", "bones",
         "womensmurderclub", "lietome", "dexter"}),
    "sitcom": (
        ["friends", "howimetyourmother"],
        {"thebigbangtheory", "scrubs", "community", "garyunmarried",
         "samanthawho", "sexandthecity"}),
}

# Séries proches : on en cache une et on regarde si elle revient
GROUPES = [
    ["stargatesg1", "stargateatlantis", "stargateuniverse"],
    ["buffy", "angel"],
    ["ncis", "ncislosangeles"],
    ["greysanatomy", "privatepractice"],
    ["battlestargalactica", "caprica"],
    ["doctorwho", "torchwood"],
]


@pytest.fixture(scope="session")
def ids(series):
    return {s["titre"].lower(): s["idSerie"] for s in series}


def noter(client, user, id_serie, note):
    res = client.post("/notes", json={"idSerie": id_serie, "note": note},
                      headers=user["headers"])
    assert res.status_code == 201, res.text


def recommander(client, user=None, limite=10):
    res = client.get("/recommandations", params={"limite": limite},
                     headers=user["headers"] if user else {})
    assert res.status_code == 200, res.text
    return res.json()


def titres(reponse):
    return [r["titre"].lower() for r in reponse["recommandations"]]


# REGLES

def test_sans_connexion(client):
    data = recommander(client, limite=5)
    assert data["type"] == "populaires"
    assert len(data["recommandations"]) <= 5
    moyennes = [r["moyenne"] for r in data["recommandations"]]
    assert moyennes == sorted(moyennes, reverse=True)


@pytest.mark.parametrize("limite", [0, 21])
def test_limite_invalide(client, limite):
    res = client.get("/recommandations", params={"limite": limite})
    assert res.status_code == 422


def test_nouvel_utilisateur(client, utilisateur):
    data = recommander(client, utilisateur)
    assert data["type"] == "personnalisees"
    assert data["recommandations"] == []


def test_que_des_notes_neutres(client, utilisateur, ids):
    noter(client, utilisateur, ids["lost"], 3)
    assert recommander(client, utilisateur)["recommandations"] == []


def test_exclusion_doublons_tri(client, utilisateur, ids):
    notes = {"lost": 5, "heroes": 4, "friends": 1}
    for titre, note in notes.items():
        noter(client, utilisateur, ids[titre], note)

    data = recommander(client, utilisateur)
    trouves = titres(data)
    scores = [r["score"] for r in data["recommandations"]]
    assert trouves, data["message"]
    assert len(trouves) <= 10
    assert len(set(trouves)) == len(trouves)
    assert not set(trouves) & set(notes)
    assert scores == sorted(scores, reverse=True)


def test_pas_de_score_negatif(client, utilisateur, ids):
    noter(client, utilisateur, ids["friends"], 1)
    data = recommander(client, utilisateur)
    assert all(r["score"] > 0 for r in data["recommandations"])


# QUALITE

@pytest.mark.parametrize("nom", PROFILS)
def test_profil(client, utilisateur, ids, series, nom):
    aimees, attendues = PROFILS[nom]
    for titre in aimees:
        noter(client, utilisateur, ids[titre], 5)

    trouves = titres(recommander(client, utilisateur))
    bons = [t for t in trouves if t in attendues]
    precision = len(bons) / len(trouves) if trouves else 0
    hasard = len(attendues) / (len(series) - len(aimees))
    print(f"\n{nom}: {trouves}\nprécision={precision:.2f} (hasard={hasard:.2f})")
    assert precision > hasard


def test_serie_cachee(client, creer_utilisateur, ids):
    reussites = essais = 0
    for groupe in GROUPES:
        for cachee in groupe:
            user = creer_utilisateur()
            for titre in groupe:
                if titre != cachee:
                    noter(client, user, ids[titre], 5)
            trouvee = cachee in titres(recommander(client, user))
            print(f"{cachee:25} {'oui' if trouvee else 'NON'}")
            reussites += trouvee
            essais += 1

    print(f"\nHit@10 = {reussites / essais:.2f}")
    assert reussites / essais >= 0.5  # seuil de départ, à augmenter
