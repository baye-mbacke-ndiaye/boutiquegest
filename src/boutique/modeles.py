"""Modèles de données et erreur métier commune."""
from dataclasses import dataclass
from datetime import datetime


class ErreurMetier(Exception):
    """Erreur levée quand une règle métier est violée."""


@dataclass
class Produit:
    code: str
    nom: str
    prix: int  # prix unitaire en FCFA
    stock: int = 0


@dataclass(frozen=True)
class Mouvement:
    date: datetime
    utilisateur: str
    code: str
    quantite: int
    type: str  # "ENTREE" ou "SORTIE"
