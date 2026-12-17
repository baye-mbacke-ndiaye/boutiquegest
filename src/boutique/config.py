"""Paramètres métier de BoutiqueGest."""

DEVISE = "FCFA"

# Seuil de Baye : anticiper les besoins de réapprovisionnement.
# Contribution de Babacar : alerter tôt pour éviter la rupture de stock.
# Valeur retenue : 10, conformément aux tests automatisés.
SEUIL_STOCK_BAS = 10
