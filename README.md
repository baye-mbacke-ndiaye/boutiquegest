# BoutiqueGest – règles métier (projet tutoré UCAB L3 IG)

Application de gestion de **stock et de ventes** d'une boutique
(budget 2 200 000 FCFA, 6 semaines). Ce dépôt contient les règles métier
testées des user stories US1 à US5, les tests unitaires et les documents de recette.

## Binôme

| Membre | Rôle principal |
|---|---|
| Membre A | US1 connexion, US2 produits, US3 entrées en stock, documents de recette |
| Membre B | US4 ventes, US5 alerte de stock bas, indicateurs de suivi |

## Exécuter les tests

```bash

```

## Démonstration

```bash
python src/demo.py
python src/boutique/indicateurs.py
```

## Organisation du dépôt

| Chemin | Contenu |
|---|---|
| `src/boutique/` | Règles métier (auth, produits, stock, ventes, alertes, indicateurs) |
| `tests/` | Tests unitaires pytest |
| `docs/` | Plan de tests, fiches d'anomalies, procès-verbal de recette |

## Conventions Git

- `main` : version stable, alimentée **uniquement** depuis `develop`.
- `develop` : intégration.
- `feature/...` : une branche par fonctionnalité, fusionnée dans `develop` avec `--no-ff`.
- Commits petits, message à l'impératif, aucun secret versionné.
