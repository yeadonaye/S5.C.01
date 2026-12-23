import os
import sys
import uuid

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from psycopg2.extensions import parse_dsn

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for chemin in (RACINE, os.path.join(RACINE, "recommendation")):
    if chemin not in sys.path:
        sys.path.insert(0, chemin)

# Si TEST_DB_URL existe, les tests utilisent cette base au lieu de la vraie
load_dotenv()
if os.getenv("TEST_DB_URL"):
    os.environ["DB_URL"] = os.environ["TEST_DB_URL"]
    # moteurDeRecherche.py lit DB_HOST, DB_PORT... et non DB_URL
    dsn = parse_dsn(os.environ["TEST_DB_URL"])
    for variable, cle in [("DB_HOST", "host"), ("DB_PORT", "port"),
                          ("DB_NAME", "dbname"), ("DB_USER", "user"),
                          ("DB_PASSWORD", "password")]:
        os.environ[variable] = dsn.get(cle, "5432" if cle == "port" else "")

from api_series.main import app  # "from main import app" si main.py est à la racine

ID_INEXISTANT = 999999999


def en_liste(data):
    """Accepte une liste directe ou un dict qui contient une liste."""
    if isinstance(data, list):
        return data
    for valeur in data.values():
        if isinstance(valeur, list):
            return valeur
    raise AssertionError(f"Aucune liste dans la réponse : {data}")


def id_de(serie):
    return serie["idSerie"] if "idSerie" in serie else serie["idserie"]


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def creer_utilisateur(client):
    """Crée des comptes temporaires, supprimés à la fin du test."""
    crees = []

    def _creer():
        infos = {
            "nom": "Test",
            "prenom": "Pytest",
            "email": f"pytest_{uuid.uuid4().hex}@example.com",
            "motDePasse": "MotDePasse123!",
        }
        res = client.post("/utilisateurs", json=infos)
        assert res.status_code == 201, res.text

        connexion = client.post("/connexion", json={
            "email": infos["email"], "motDePasse": infos["motDePasse"]})
        assert connexion.status_code == 200, connexion.text

        utilisateur = {
            **infos,
            "id": res.json()["idUtilisateur"],
            "headers": {"Authorization": f"Bearer {connexion.json()['token']}"},
        }
        crees.append(utilisateur)
        return utilisateur

    yield _creer

    # Les notes sont supprimées en cascade avec le compte
    for u in crees:
        client.delete("/utilisateurs/moi", headers=u["headers"])


@pytest.fixture
def utilisateur(creer_utilisateur):
    return creer_utilisateur()


@pytest.fixture(scope="session")
def series(client):
    res = client.get("/series")
    assert res.status_code == 200, res.text
    liste = en_liste(res.json())
    assert liste, "La base ne contient aucune série"
    return liste


@pytest.fixture
def id_serie(series):
    return id_de(series[0])
