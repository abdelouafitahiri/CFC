"""
Service Utilisateur — gestion des comptes et de l'authentification.
User Service — account management and authentication.
"""

from app.extensions import db
from app.models.utilisateur import Utilisateur
from app.models.role import Role
from app.models.enums import RoleType


class UtilisateurService:
    """Service de gestion des utilisateurs."""

    @staticmethod
    def creer_utilisateur(nom: str, prenom: str, email: str, mot_de_passe: str,
                          role_type: RoleType = RoleType.CANDIDAT,
                          etablissement_id: int = None) -> Utilisateur:
        """
        Crée un nouvel utilisateur avec le rôle spécifié.

        Args:
            nom: Nom de famille
            prenom: Prénom
            email: Adresse email (unique)
            mot_de_passe: Mot de passe en clair (sera hashé)
            role_type: Type de rôle à attribuer
            etablissement_id: ID de l'établissement (pour ADMIN_ETABLISSEMENT)

        Returns:
            Utilisateur créé

        Raises:
            ValueError: Si l'email existe déjà
        """
        if Utilisateur.query.filter_by(email=email).first():
            raise ValueError(f"L'email '{email}' est déjà utilisé.")

        utilisateur = Utilisateur(
            nom=nom,
            prenom=prenom,
            email=email
        )
        utilisateur.mot_de_passe = mot_de_passe

        # Attribuer le rôle
        role = Role.query.filter_by(type=role_type).first()
        if role:
            utilisateur.roles.append(role)

        # Lier à un établissement si nécessaire
        if etablissement_id and role_type == RoleType.ADMIN_ETABLISSEMENT:
            utilisateur.etablissement_id = etablissement_id

        db.session.add(utilisateur)
        db.session.commit()

        return utilisateur

    @staticmethod
    def authentifier(email: str, mot_de_passe: str) -> Utilisateur | None:
        """
        Authentifie un utilisateur par email et mot de passe.

        Returns:
            Utilisateur si authentification réussie, None sinon
        """
        utilisateur = Utilisateur.query.filter_by(email=email, actif=True).first()
        if utilisateur and utilisateur.verifier_mot_de_passe(mot_de_passe):
            return utilisateur
        return None

    @staticmethod
    def obtenir_par_id(user_id: int) -> Utilisateur | None:
        """Obtient un utilisateur par son ID."""
        return db.session.get(Utilisateur, user_id)

    @staticmethod
    def lister_par_role(role_type: RoleType) -> list[Utilisateur]:
        """Liste tous les utilisateurs ayant un rôle donné."""
        return Utilisateur.query.join(Utilisateur.roles).filter(
            Role.type == role_type
        ).all()

    @staticmethod
    def lister_admins_etablissement(etablissement_id: int) -> list[Utilisateur]:
        """Liste les admins d'un établissement donné."""
        return Utilisateur.query.join(Utilisateur.roles).filter(
            Role.type == RoleType.ADMIN_ETABLISSEMENT,
            Utilisateur.etablissement_id == etablissement_id
        ).all()

    @staticmethod
    def modifier_utilisateur(user_id: int, **kwargs) -> Utilisateur:
        """Met à jour un utilisateur."""
        utilisateur = db.session.get(Utilisateur, user_id)
        if not utilisateur:
            raise ValueError("Utilisateur non trouvé.")

        for key, value in kwargs.items():
            if key == 'mot_de_passe':
                utilisateur.mot_de_passe = value
            elif hasattr(utilisateur, key):
                setattr(utilisateur, key, value)

        db.session.commit()
        return utilisateur

    @staticmethod
    def desactiver_utilisateur(user_id: int):
        """Désactive un compte utilisateur."""
        utilisateur = db.session.get(Utilisateur, user_id)
        if utilisateur:
            utilisateur.actif = False
            db.session.commit()

    @staticmethod
    def ajouter_role(user_id: int, role_type: RoleType):
        """Ajoute un rôle à un utilisateur."""
        utilisateur = db.session.get(Utilisateur, user_id)
        role = Role.query.filter_by(type=role_type).first()
        if utilisateur and role and role not in utilisateur.roles:
            utilisateur.roles.append(role)
            db.session.commit()
