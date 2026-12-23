import pytest

from .conftest import ID_INEXISTANT, en_liste, id_de


def noter(client, user, id_serie, note):
    return client.post("/notes", json={"idSerie": id_serie, "note": note},
                       headers=user["headers"])


def test_nouvel_utilisateur_sans_note(client, utilisateur):
    res = client.get("/notes", headers=utilisateur["headers"])
    assert res.status_code == 200
    assert en_liste(res.json()) == []


def test_cycle_complet(client, utilisateur, id_serie):
    h = utilisateur["headers"]
    url = f"/notes/{id_serie}"

    assert noter(client, utilisateur, id_serie, 4).status_code == 201

    res = client.get(url, headers=h)
    assert res.status_code == 200
    assert res.json()["note"] == 4
    assert len(en_liste(client.get("/notes", headers=h).json())) == 1

    assert client.put(url, json={"note": 2}, headers=h).status_code == 200
    assert client.get(url, headers=h).json()["note"] == 2

    assert client.delete(url, headers=h).status_code == 200
    assert client.get(url, headers=h).status_code == 404


def test_noter_deux_fois(client, utilisateur, id_serie):
    assert noter(client, utilisateur, id_serie, 4).status_code == 201
    assert noter(client, utilisateur, id_serie, 5).status_code == 409


@pytest.mark.parametrize("note", [1, 5])
def test_notes_aux_limites(client, utilisateur, id_serie, note):
    assert noter(client, utilisateur, id_serie, note).status_code == 201


@pytest.mark.parametrize("note", [0, 6, -1, 3.5, "abc", None])
def test_note_invalide(client, utilisateur, id_serie, note):
    assert noter(client, utilisateur, id_serie, note).status_code == 422


def test_modifier_avec_note_invalide(client, utilisateur, id_serie):
    noter(client, utilisateur, id_serie, 3)
    res = client.put(f"/notes/{id_serie}", json={"note": 10},
                     headers=utilisateur["headers"])
    assert res.status_code == 422


def test_noter_serie_inexistante(client, utilisateur):
    assert noter(client, utilisateur, ID_INEXISTANT, 3).status_code == 404


def test_lire_modifier_supprimer_sans_note(client, utilisateur, id_serie):
    h = utilisateur["headers"]
    url = f"/notes/{id_serie}"
    assert client.get(url, headers=h).status_code == 404
    assert client.put(url, json={"note": 3}, headers=h).status_code == 404
    assert client.delete(url, headers=h).status_code == 404


def test_un_utilisateur_ne_touche_pas_aux_notes_dun_autre(
        client, creer_utilisateur, id_serie):
    a, b = creer_utilisateur(), creer_utilisateur()
    noter(client, a, id_serie, 5)
    url = f"/notes/{id_serie}"

    assert client.get(url, headers=b["headers"]).status_code == 404
    assert client.delete(url, headers=b["headers"]).status_code == 404
    assert client.get(url, headers=a["headers"]).json()["note"] == 5


def test_note_moyenne(client, creer_utilisateur, series):
    # On cherche une série sans note pour connaître la moyenne attendue
    for serie in series:
        sid = id_de(serie)
        if not client.get(f"/note/{sid}").json()["noteMoyenne"]:
            break
    else:
        pytest.skip("Toutes les séries ont déjà une note")

    noter(client, creer_utilisateur(), sid, 2)
    noter(client, creer_utilisateur(), sid, 5)

    res = client.get(f"/note/{sid}")
    assert res.status_code == 200
    assert float(res.json()["noteMoyenne"]) == pytest.approx(3.5)
