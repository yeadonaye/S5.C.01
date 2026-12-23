from .conftest import ID_INEXISTANT, id_de

NB_SERIES = 127


def test_accueil(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["status"] == "succès"


def test_liste_publique(client):
    assert client.get("/series").status_code == 200


def test_nombre_de_series(series):
    assert len(series) == NB_SERIES


def test_identifiants_uniques(series):
    ids = [id_de(s) for s in series]
    assert len(ids) == len(set(ids))


def test_chaque_serie_a_un_titre(series):
    for s in series:
        assert str(s.get("titre", "")).strip(), f"Titre manquant : {s}"


def test_note_moyenne_publique(client, id_serie):
    res = client.get(f"/note/{id_serie}")
    assert res.status_code == 200
    assert res.json()["idSerie"] == id_serie
    moyenne = res.json()["noteMoyenne"]
    assert moyenne is None or 0 <= float(moyenne) <= 5


def test_note_moyenne_serie_inexistante(client):
    res = client.get(f"/note/{ID_INEXISTANT}")
    assert res.status_code == 200
    assert not res.json()["noteMoyenne"]


def test_note_moyenne_id_invalide(client):
    assert client.get("/note/abc").status_code == 422
