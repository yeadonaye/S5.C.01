import uuid

import pytest


def inscription(**changements):
    donnees = {
        "nom": "Test",
        "prenom": "Pytest",
        "email": f"pytest_{uuid.uuid4().hex}@example.com",
        "motDePasse": "MotDePasse123!",
    }
    donnees.update(changements)
    return donnees


def test_afficher_compte(client, utilisateur):
    res = client.get("/utilisateurs/moi", headers=utilisateur["headers"])
    assert res.status_code == 200
    assert res.json()["email"] == utilisateur["email"]
    assert res.json()["nom"] == utilisateur["nom"]


def test_le_mot_de_passe_nest_jamais_renvoye(client, utilisateur):
    res = client.get("/utilisateurs/moi", headers=utilisateur["headers"])
    assert not any("motdepasse" in cle.lower() for cle in res.json())


def test_email_deja_utilise(client, utilisateur):
    res = client.post("/utilisateurs", json=inscription(email=utilisateur["email"]))
    assert res.status_code == 400


@pytest.mark.parametrize("champ, valeur", [
    ("email", "pas-un-email"),
    ("motDePasse", "court"),
    ("nom", ""),
    ("prenom", ""),
    ("nom", "a" * 101),
])
def test_inscription_invalide(client, champ, valeur):
    res = client.post("/utilisateurs", json=inscription(**{champ: valeur}))
    assert res.status_code == 422


def test_inscription_champ_manquant(client):
    donnees = inscription()
    del donnees["email"]
    assert client.post("/utilisateurs", json=donnees).status_code == 422


def test_modifier_nom(client, utilisateur):
    res = client.put("/utilisateurs/moi", json={"nom": "Nouveau"},
                     headers=utilisateur["headers"])
    assert res.status_code == 200
    compte = client.get("/utilisateurs/moi", headers=utilisateur["headers"]).json()
    assert compte["nom"] == "Nouveau"
    assert compte["prenom"] == utilisateur["prenom"]  # inchangé


def test_modifier_nom_vide_refuse(client, utilisateur):
    res = client.put("/utilisateurs/moi", json={"nom": ""},
                     headers=utilisateur["headers"])
    assert res.status_code in (400, 422)


def test_modifier_email_vers_un_email_pris(client, creer_utilisateur):
    a, b = creer_utilisateur(), creer_utilisateur()
    res = client.put("/utilisateurs/moi", json={"email": a["email"]},
                     headers=b["headers"])
    assert res.status_code == 400


def test_changer_mdp_sans_ancien(client, utilisateur):
    res = client.put("/utilisateurs/moi",
                     json={"nouveauMotDePasse": "Nouveau12345!"},
                     headers=utilisateur["headers"])
    assert res.status_code == 400


def test_changer_mdp_mauvais_ancien(client, utilisateur):
    res = client.put("/utilisateurs/moi",
                     json={"nouveauMotDePasse": "Nouveau12345!",
                           "ancienMotDePasse": "faux-mot-de-passe"},
                     headers=utilisateur["headers"])
    assert res.status_code == 403


def test_changer_mdp(client, utilisateur):
    res = client.put("/utilisateurs/moi",
                     json={"nouveauMotDePasse": "Nouveau12345!",
                           "ancienMotDePasse": utilisateur["motDePasse"]},
                     headers=utilisateur["headers"])
    assert res.status_code == 200

    ancien = client.post("/connexion", json={
        "email": utilisateur["email"], "motDePasse": utilisateur["motDePasse"]})
    nouveau = client.post("/connexion", json={
        "email": utilisateur["email"], "motDePasse": "Nouveau12345!"})
    assert ancien.status_code == 401
    assert nouveau.status_code == 200


def test_supprimer_compte(client, utilisateur):
    headers = utilisateur["headers"]
    assert client.delete("/utilisateurs/moi", headers=headers).status_code == 200
    assert client.get("/utilisateurs/moi", headers=headers).status_code == 404
    assert client.delete("/utilisateurs/moi", headers=headers).status_code == 404

    connexion = client.post("/connexion", json={
        "email": utilisateur["email"], "motDePasse": utilisateur["motDePasse"]})
    assert connexion.status_code == 401
