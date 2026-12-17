"""US4 + US5 : ventes et alertes stock bas."""

from datetime import datetime

import pytest

from boutique.ventes import (
    SEUIL_ALERTE,
    ErreurVente,
    calculer_total,
    enregistrer_vente,
    produits_en_alerte,
)

def test_ct07_vente_normale(catalogue):
    """CT7 - US4 : vente 2 x 6001, total 7000, stock 24 -> 22."""
    historique = []
    quand = datetime(2026, 12, 16, 10, 0)
    total, mouvements = enregistrer_vente(
        catalogue, [{"code": "6001", "quantite": 2}], "babacar", historique, maintenant=quand
    )
    assert total == 7000
    assert catalogue.trouver("6001").stock == 22
    assert len(historique) == 1
    assert (mouvements[0].date, mouvements[0].utilisateur, mouvements[0].type) == (quand, "babacar", "SORTIE")

def test_ct08_total_deux_lignes(catalogue):
    """US4 : 2 x 3500 + 1 x 1800 = 8800."""
    lignes = [{"code": "6001", "quantite": 2}, {"code": "6002", "quantite": 1}]
    assert calculer_total(catalogue, lignes) == 8800

def test_ct09_vente_stock_insuffisant_refusee(catalogue):
    """CT9 - US4 : stock 3, demande 5 -> refus, stock inchangé, pas de mouvement."""
    historique = []
    with pytest.raises(ErreurVente, match="Stock insuffisant"):
        enregistrer_vente(catalogue, [{"code": "6002", "quantite": 5}], "babacar", historique)
    assert catalogue.trouver("6002").stock == 3
    assert historique == []

def test_ct10_vente_quantite_invalide_refusee(catalogue):
    """US4 : quantité 0 -> refus."""
    historique = []
    with pytest.raises(ErreurVente, match="strictement positive"):
        enregistrer_vente(catalogue, [{"code": "6001", "quantite": 0}], "babacar", historique)
    assert catalogue.trouver("6001").stock == 24

def test_ct11_alerte_stock_bas(catalogue):
    """CT11 - US5 : seuil 10, 6002 à 3 est en alerte, 6001 à 24 ne l'est pas."""
    alertes = produits_en_alerte(catalogue, seuil=SEUIL_ALERTE)
    codes = [p.code for p in alertes]
    assert "6002" in codes
    assert "6001" not in codes

def test_ct12_alerte_seuil_inclus(catalogue):
    """US5 : stock == seuil (10) -> alerte aussi, car <= 10."""
    catalogue.trouver("6001").stock = 10
    alertes = produits_en_alerte(catalogue, seuil=10)
    codes = [p.code for p in alertes]
    assert "6001" in codes