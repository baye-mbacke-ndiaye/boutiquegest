"""US4 - Enregistrement d'une vente.
US5 - Alertes stock bas."""

from datetime import datetime

from boutique.modeles import ErreurMetier, Mouvement

SEUIL_ALERTE = 10

class ErreurVente(ErreurMetier):
    pass

def calculer_total(catalogue, lignes):
    """Calcule le montant total d'une vente.

    lignes = [{"code": "6001", "quantite": 2}, ...]
    Le prix est pris dans le catalogue.
    """
    total = 0
    for ligne in lignes:
        if ligne["quantite"] <= 0:
            raise ErreurVente("La quantité vendue doit être strictement positive")
        produit = catalogue.trouver(ligne["code"])
        total += ligne["quantite"] * produit.prix
    return total

def enregistrer_vente(catalogue, lignes, utilisateur, historique, maintenant=None):
    """Enregistre une vente, met à jour le stock, trace les mouvements SORTIE.

    Refuse si : produit inconnu, quantité <= 0, stock insuffisant.
    Si refus, le stock n'est PAS modifié.
    Retourne : (total, [mouvements])
    """
    # 1. On vérifie TOUT avant de modifier quoi que ce soit
    for ligne in lignes:
        if ligne["quantite"] <= 0:
            raise ErreurVente("La quantité vendue doit être strictement positive")
        produit = catalogue.trouver(ligne["code"])
        if produit.stock < ligne["quantite"]:
            raise ErreurVente(
                f"Stock insuffisant pour {ligne['code']} : "
                f"stock {produit.stock}, demandé {ligne['quantite']}"
            )

    # 2. On calcule le total
    total = calculer_total(catalogue, lignes)

    # 3. On met à jour le stock + on trace
    mouvements = []
    date = maintenant or datetime.now()
    for ligne in lignes:
        produit = catalogue.trouver(ligne["code"])
        produit.stock -= ligne["quantite"]
        mouvement = Mouvement(date, utilisateur, ligne["code"], ligne["quantite"], "SORTIE")
        historique.append(mouvement)
        mouvements.append(mouvement)

    return total, mouvements

def produits_en_alerte(catalogue, seuil=SEUIL_ALERTE):
    """US5 : retourne les produits dont stock <= seuil (par défaut 10)."""
    return [p for p in catalogue.tous() if p.stock <= seuil]