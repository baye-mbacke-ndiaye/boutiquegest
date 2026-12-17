"""US1 – Connexion : vérification des identifiants (mots de passe hachés)."""
import hashlib
import hmac
import os

from boutique.modeles import ErreurMetier

ROLES = ("vendeur", "gerant")
MESSAGE_ECHEC = "Identifiant ou mot de passe incorrect"


class ErreurConnexion(ErreurMetier):
    pass


def _hacher(mot_de_passe: str, sel: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode("utf-8"), sel, 100_000)


class Utilisateurs:
    def __init__(self):
        self._comptes = {}

    def creer(self, login: str, mot_de_passe: str, role: str) -> None:
        if role not in ROLES:
            raise ValueError(f"Rôle inconnu : {role}")
        sel = os.urandom(16)
        self._comptes[login] = (sel, _hacher(mot_de_passe, sel), role)

    def connecter(self, login: str, mot_de_passe: str) -> str:
        """Retourne le rôle de l'utilisateur ou lève ErreurConnexion."""
        compte = self._comptes.get(login)
        if compte is None:
            raise ErreurConnexion(MESSAGE_ECHEC)
        sel, empreinte, role = compte
        if not hmac.compare_digest(empreinte, _hacher(mot_de_passe, sel)):
            raise ErreurConnexion(MESSAGE_ECHEC)
        return role
