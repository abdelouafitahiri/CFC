"""
Service Formation — logique métier des formations.
Formation Service — training program business logic.
"""

from app.extensions import db
from app.models.formation import Formation
from app.models.etablissement import Etablissement
from app.models.enums import EtatFormation


class FormationService:
    """Service de gestion des formations."""

    @staticmethod
    def creer_formation(intitule: str, etablissement_id: int, **kwargs) -> Formation:
        """
        Crée une nouvelle formation (état = BROUILLON).

        Args:
            intitule: Intitulé de la formation
            etablissement_id: ID de l'établissement parent

        Returns:
            Formation créée
        """
        etablissement = db.session.get(Etablissement, etablissement_id)
        if not etablissement:
            raise ValueError("Établissement non trouvé.")

        formation = Formation(
            intitule=intitule,
            etablissement_id=etablissement_id,
            etat=EtatFormation.BROUILLON,
            **kwargs
        )

        db.session.add(formation)
        db.session.commit()

        return formation

    @staticmethod
    def modifier_formation(formation_id: int, **kwargs) -> Formation:
        """Met à jour une formation."""
        formation = db.session.get(Formation, formation_id)
        if not formation:
            raise ValueError("Formation non trouvée.")

        for key, value in kwargs.items():
            if hasattr(formation, key):
                setattr(formation, key, value)

        db.session.commit()
        return formation

    @staticmethod
    def publier_formation(formation_id: int) -> Formation:
        """
        Publie une formation (BROUILLON → PUBLIEE).
        Seul l'Admin d'établissement peut effectuer cette action.
        """
        formation = db.session.get(Formation, formation_id)
        if not formation:
            raise ValueError("Formation non trouvée.")

        formation.publier()
        db.session.commit()
        return formation

    @staticmethod
    def archiver_formation(formation_id: int) -> Formation:
        """Archive une formation (PUBLIEE → ARCHIVEE)."""
        formation = db.session.get(Formation, formation_id)
        if not formation:
            raise ValueError("Formation non trouvée.")

        formation.archiver()
        db.session.commit()
        return formation

    @staticmethod
    def remettre_brouillon(formation_id: int) -> Formation:
        """Remet une formation en brouillon."""
        formation = db.session.get(Formation, formation_id)
        if not formation:
            raise ValueError("Formation non trouvée.")

        formation.remettre_brouillon()
        db.session.commit()
        return formation

    @staticmethod
    def lister_catalogue(etablissement_id: int = None) -> list[Formation]:
        """
        Liste les formations publiées (catalogue public).

        Args:
            etablissement_id: Filtrer par établissement (optionnel)
        """
        query = Formation.query.filter_by(etat=EtatFormation.PUBLIEE)
        if etablissement_id:
            query = query.filter_by(etablissement_id=etablissement_id)
        return query.order_by(Formation.intitule).all()

    @staticmethod
    def lister_par_etablissement(etablissement_id: int) -> list[Formation]:
        """Liste toutes les formations d'un établissement (tous états)."""
        return Formation.query.filter_by(
            etablissement_id=etablissement_id
        ).order_by(Formation.date_creation.desc()).all()

    @staticmethod
    def lister_par_coordinateur(coordinateur_id: int) -> list[Formation]:
        """Liste les formations assignées à un coordinateur."""
        from app.models.utilisateur import Utilisateur
        coordinateur = db.session.get(Utilisateur, coordinateur_id)
        if not coordinateur:
            return []
        return coordinateur.formations_coordonnees.all()

    @staticmethod
    def obtenir_par_id(formation_id: int) -> Formation | None:
        """Obtient une formation par son ID."""
        return db.session.get(Formation, formation_id)

    @staticmethod
    def ajouter_coordinateur(formation_id: int, coordinateur_id: int):
        """Ajoute un coordinateur à une formation."""
        from app.models.utilisateur import Utilisateur
        from app.models.enums import RoleType

        formation = db.session.get(Formation, formation_id)
        coordinateur = db.session.get(Utilisateur, coordinateur_id)

        if not formation or not coordinateur:
            raise ValueError("Formation ou coordinateur non trouvé.")
        if not coordinateur.has_role(RoleType.COORDINATEUR):
            raise ValueError("L'utilisateur n'a pas le rôle Coordinateur.")

        if coordinateur not in formation.coordinateurs:
            formation.coordinateurs.append(coordinateur)
            db.session.commit()
