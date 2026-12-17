# BoutiqueGest – Application de gestion de stock et de ventes

## 1. Présentation du projet

BoutiqueGest est une application Python de gestion des activités d'une boutique. Elle permet de gérer les utilisateurs, les produits, les entrées en stock, les ventes et les alertes de stock bas.

- Projet tutoré : UCAB – Licence 3 Informatique de Gestion
- Budget prévisionnel : 2 200 000 FCFA
- Durée prévisionnelle : 6 semaines
- Technologies : Python, Streamlit et pytest

## 2. Fonctionnalités

| User Story | Fonctionnalité |
|---|---|
| US1 | Connexion des utilisateurs |
| US2 | Gestion des produits |
| US3 | Entrées en stock |
| US4 | Enregistrement des ventes |
| US5 | Alertes de stock bas |

## 3. Installation

Prérequis : Python 3.10+ et Git.

Cloner le dépôt :

```bash
git clone https://github.com/baye-mbacke-ndiaye/boutiquegest.git
cd boutiquegest
```

Créer un environnement virtuel :

```bash
py -m venv .venv
```

Activer l'environnement sous Windows :

```powershell
.\.venv\Scripts\Activate.ps1
```

Installer les dépendances :

```bash
py -m pip install -r requirements.txt
```

## 4. Lancer l'application

Depuis la racine du dépôt :

```powershell
py -m streamlit run app.py
```

Au premier lancement, créez un compte gérant. Celui-ci peut ensuite créer des
comptes vendeurs depuis la page « Profil ». Les vendeurs peuvent enregistrer des
ventes et consulter les produits, les alertes et l'historique.

Les comptes, produits, mouvements et ventes sont conservés dans la session
Streamlit en cours. Ils ne sont pas persistés après la fermeture de la session ;
une base de données sera nécessaire pour un déploiement durable.

## 5. Exécution des tests

Lancer l'ensemble des tests automatisés :

```bash
py -m pytest -v
```

Les tests couvrent les cinq user stories et les principaux cas normaux et erreurs.

Dernière vérification réalisée : 21 tests réussis.

## 6. Organisation du dépôt

```text
boutiquegest/
├── src/
│   └── boutique/
│       ├── auth.py
│       ├── config.py
│       ├── modeles.py
│       ├── produits.py
│       ├── stock.py
│       └── ventes.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_produits.py
│   ├── test_stock.py
│   └── test_ventes_alertes.py
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## 7. Organisation Git

- `main` : version stable du projet.
- `develop` : branche d'intégration.
- `feature/...` : branches de développement des fonctionnalités.

Les fonctionnalités sont intégrées dans `develop` après vérification. La branche `main` reçoit uniquement les versions stables issues de `develop`.

Un exercice de conflit Git a également été réalisé entre les deux membres du binôme, puis résolu et publié sur GitHub.

## 8. Dépôt GitHub

https://github.com/baye-mbacke-ndiaye/boutiquegest.git


## 9. Équipe du projet et répartition des contributions

Le projet BoutiqueGest est réalisé par une équipe de six membres.

| Membre | Contributions principales |
|---|---|
| Mbacke Ndiaye | US1 : connexion et authentification |
| Babacar Ndao | US2 : gestion des produits |
| Modou Marame Ndiaye | US3 : entrées en stock |
| Ngone Faye | US4 : enregistrement des ventes |
| Bara Ndiaye | US5 : alertes de stock bas |
| Fatou Gadiaga | Coordination, plan de tests, recette et documentation |

Les six membres participent collectivement aux tests finaux, à la validation des fonctionnalités et à la préparation de la soutenance.

La répartition des responsabilités permet d'organiser le travail et de faciliter le suivi des contributions individuelles.
