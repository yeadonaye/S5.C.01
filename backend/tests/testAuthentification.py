from datetime import datetime, timedelta, timezone

import jwt
import pytest

from api_series.auth import ALGORITHME, JWT_SECRET

ROUTES_PROTEGEES = [
    ("GET", "/utilisateurs/moi", None),
    ("PUT", "/utilisateurs/moi", {"nom": "X"}),
    ("DELETE", "/utilisateurs/moi", None),
    ("GET", "/notes", None),
    ("POST", "/notes", {"idSerie": 1, "note": 3}),
    ("GET", "/notes/1", None),
    ("PUT", "/notes/1", {"note": 3}),
    ("DELETE", "/notes/1", None),
]


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_connexion_reussie(client, utilisateur):
    res = client.post("/connexion", json={
        "email": utilisateur["email"], "motDePasse": utilisateur["motDePasse"]})
    assert res.status_code == 200
    data = res.json()
    assert data["token"]
    assert data["typeToken"] == "bearer"
    assert data["utilisateur"]["idUtilisateur"] == utilisateur["id"]
    assert not any("motdepasse" in c.lower() for c in data["utilisateur"])


def test_mauvais_mot_de_passe(client, utilisateur):
    res = client.post("/connexion", json={
        "email": utilisateur["email"], "motDePasse": "mauvais-mot-de-passe"})
    assert res.status_code == 401


def test_email_inconnu(client):
    res = client.post("/connexion", json={
        "email": "personne_inconnue@example.com", "motDePasse": "MotDePasse123!"})
    assert res.status_code == 401


def test_injection_sql_dans_le_mot_de_passe(client, utilisateur):
    res = client.post("/connexion", json={
        "email": utilisateur["email"], "motDePasse": "' OR '1'='1"})
    assert res.status_code == 401


@pytest.mark.parametrize("methode, url, corps", ROUTES_PROTEGEES)
def test_sans_token(client, methode, url, corps):
    res = client.request(methode, url, json=corps)
    # 401 ou 403 selon la version de FastAPI
    assert res.status_code in (401, 403)


@pytest.mark.parametrize("methode, url, corps", ROUTES_PROTEGEES)
def test_token_invalide(client, methode, url, corps):
    res = client.request(methode, url, json=corps, headers=bearer("abc.def.ghi"))
    assert res.status_code == 401


def test_token_expire(client, utilisateur):
    expire = datetime.now(timezone.utc) - timedelta(hours=1)
    token = jwt.encode({"sub": str(utilisateur["id"]), "exp": expire},
                       JWT_SECRET, algorithm=ALGORITHME)
    assert client.get("/utilisateurs/moi", headers=bearer(token)).status_code == 401


def test_token_signe_avec_une_autre_cle(client, utilisateur):
    token = jwt.encode({"sub": str(utilisateur["id"])},
                       "une-autre-cle-secrete-de-plus-de-32-caracteres",
                       algorithm=ALGORITHME)
    assert client.get("/utilisateurs/moi", headers=bearer(token)).status_code == 401


@pytest.mark.parametrize("url", ["/recommandations", "/utilisateurs/moi"])
def test_token_invalide_sur_routes_de_lecture(client, url):
    assert client.get(url, headers=bearer("faux")).status_code == 401


def test_recommandations_apres_suppression_du_compte(client, utilisateur):
    client.delete("/utilisateurs/moi", headers=utilisateur["headers"])
    res = client.get("/recommandations", headers=utilisateur["headers"])
    assert res.status_code == 401
