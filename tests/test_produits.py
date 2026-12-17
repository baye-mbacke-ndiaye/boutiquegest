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


def test_modifier_produit_preserve_son_stock(catalogue):
    catalogue.modifier("6001", "Savon premium", 3900)
    produit = catalogue.trouver("6001")
    assert (produit.nom, produit.prix, produit.stock) == ("Savon premium", 3900, 24)


def test_supprimer_produit_refuse_si_stock_non_nul(catalogue):
    with pytest.raises(ErreurCatalogue, match="stock n'est pas nul"):
        catalogue.supprimer("6001")
    assert catalogue.trouver("6001").stock == 24


def test_supprimer_produit_sans_stock(catalogue):
    catalogue.trouver("6001").stock = 0
    catalogue.supprimer("6001")
    assert [produit.code for produit in catalogue.tous()] == ["6002"]
