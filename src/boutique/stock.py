"""US3 – Entrées en stock."""
from datetime import datetime

from boutique.modeles import ErreurMetier, Mouvement


class ErreurStock(ErreurMetier):
    pass


def entree_stock(catalogue, code, quantite, utilisateur, historique, maintenant=None):
    """Ajoute `quantite` au stock du produit et enregistre le mouvement.

    Refuse toute quantité nulle ou négative (anomalie AN-01).
    """
    if quantite <= 0:
        raise ErreurStock("La quantité d'une entrée doit être strictement positive")
    produit = catalogue.trouver(code)
    produit.stock += quantite
    mouvement = Mouvement(maintenant or datetime.now(), utilisateur, code, quantite, "ENTREE")
    historique.append(mouvement)
    return mouvement

