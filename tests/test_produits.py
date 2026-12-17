import pytest

from boutique.produits import Catalogue, ErreurCatalogue


def test_ct03_ajout_produit_valide():
    """CT3 – US2 : un produit valide est ajouté et retrouvable par son code."""
    c = Catalogue()
    c.ajouter("7001", "Riz 5 kg", 4200, stock=10)
    produit = c.trouver("7001")
    assert (produit.nom, produit.prix, produit.stock) == ("Riz 5 kg", 4200, 10)


def test_ct04_ajout_refuse_code_duplique_ou_prix_invalide(catalogue):
    """CT4 – US2 : code déjà utilisé ou prix <= 0, ajout refusé."""
    with pytest.raises(ErreurCatalogue, match="déjà utilisé"):
        catalogue.ajouter("6001", "Doublon", 1000)
    with pytest.raises(ErreurCatalogue, match="strictement positif"):
        catalogue.ajouter("7002", "Prix nul", 0)
    assert len(catalogue.tous()) == 2


def test_modifier_prix(catalogue):
    catalogue.modifier_prix("6001", 3600)
    assert catalogue.trouver("6001").prix == 3600
