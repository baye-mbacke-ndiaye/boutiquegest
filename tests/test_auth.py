import pytest

from boutique.auth import ErreurConnexion, Utilisateurs


@pytest.fixture
def comptes():
    u = Utilisateurs()
    u.creer("awa", "Secret#2026", "vendeur")
    u.creer("moussa", "Gerant#2026", "gerant")
    return u


def test_ct01_connexion_valide(comptes):
    """CT1 – US1 : identifiants corrects, accès accordé avec le bon rôle."""
    assert comptes.connecter("awa", "Secret#2026") == "vendeur"
    assert comptes.connecter("moussa", "Gerant#2026") == "gerant"


def test_ct02_mot_de_passe_errone_refuse(comptes):
    """CT2 – US1 : mot de passe erroné, accès refusé avec message d'erreur."""
    with pytest.raises(ErreurConnexion, match="incorrect"):
        comptes.connecter("awa", "mauvais")


def test_login_inconnu_meme_message(comptes):
    """Un login inconnu ne doit pas révéler que le compte n'existe pas."""
    with pytest.raises(ErreurConnexion, match="Identifiant ou mot de passe incorrect"):
        comptes.connecter("inconnu", "Secret#2026")


def test_mot_de_passe_jamais_stocke_en_clair(comptes):
    _, empreinte, _ = comptes._comptes["awa"]
    assert b"Secret#2026" not in empreinte
