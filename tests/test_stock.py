from datetime import datetime

import pytest

from boutique.stock import ErreurStock, entree_stock


def test_ct05_entree_valide_met_a_jour_le_stock(catalogue):
    """CT5 – US3 : entrée de 10 sur un stock de 3, stock à 13, mouvement tracé."""
    historique = []
    quand = datetime(2026, 12, 16, 9, 30)
    mouvement = entree_stock(catalogue, "6002", 10, "moussa", historique, maintenant=quand)
    assert catalogue.trouver("6002").stock == 13
    assert historique == [mouvement]
    assert (mouvement.date, mouvement.utilisateur, mouvement.type) == (quand, "moussa", "ENTREE")


@pytest.mark.parametrize("quantite", [0, -5])
def test_ct06_entree_quantite_invalide_refusee(catalogue, quantite):
    """CT6 – US3 : quantité nulle ou négative, entrée refusée, stock inchangé."""
    historique = []
    with pytest.raises(ErreurStock, match="strictement positive"):
        entree_stock(catalogue, "6002", quantite, "moussa", historique)
    assert catalogue.trouver("6002").stock == 3
    assert historique == []
