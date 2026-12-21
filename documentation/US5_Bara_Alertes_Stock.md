\# US5 — Alertes de stock bas



\*\*Responsable :\*\* Bara Ndiaye

\*\*Branche Git :\*\* feature/alertes-stock



\## 1. Objectif

Identifier les produits dont le stock atteint ou descend sous le seuil d'alerte.



\## 2. Règle de gestion

Le seuil d'alerte est fixé à 10 unités.

Un produit est en alerte lorsque son stock est inférieur ou égal à 10.



\## 3. Fonction concernée

La fonction produits\_en\_alerte(catalogue, seuil=SEUIL\_ALERTE)

permet d'identifier les produits concernés.



\## 4. Tests de validation

\- CT11 : détection des produits ayant un stock inférieur au seuil.

\- CT12 : détection des produits ayant exactement 10 unités.



\## 5. Contribution

Documentation de la règle de gestion et des tests associés à l'US5.

