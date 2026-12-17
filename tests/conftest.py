import pytest

from boutique.produits import Catalogue


@pytest.fixture
def catalogue():
    """Catalogue de test : mêmes données que l'exemple du cours."""
    c = Catalogue()
    c.ajouter("6001", "Savon 200 g", 3500, stock=24)
    c.ajouter("6002", "Lait en poudre 400 g", 1800, stock=3)
    return c
