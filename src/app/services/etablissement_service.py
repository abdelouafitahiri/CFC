"""
Service Etablissement — gestion des établissements.
Etablissement Service — institution management.
"""

from app.extensions import db
from app.models.etablissement import Etablissement


class EtablissementService:
    """Service de gestion des établissements."""

    @staticmethod
    def creer_etablissement(nom: str, code: str, **kwargs) -> Etablissement:
        """Crée un nouvel établissement."""
        if Etablissement.query.filter_by(code=code).first():
            raise ValueError(f"Le code '{code}' est déjà utilisé.")

        etablissement = Etablissement(nom=nom, code=code, **kwargs)
        db.session.add(etablissement)
        db.session.commit()
        return etablissement

    @staticmethod
    def modifier_etablissement(etab_id: int, **kwargs) -> Etablissement:
        """Met à jour un établissement."""
        etablissement = db.session.get(Etablissement, etab_id)
        if not etablissement:
            raise ValueError("Établissement non trouvé.")

        for key, value in kwargs.items():
            if hasattr(etablissement, key):
                setattr(etablissement, key, value)

        db.session.commit()
        return etablissement

    @staticmethod
    def lister_tous() -> list[Etablissement]:
        """Liste tous les établissements actifs."""
        return Etablissement.query.filter_by(actif=True).order_by(Etablissement.nom).all()

    @staticmethod
    def obtenir_par_id(etab_id: int) -> Etablissement | None:
        """Obtient un établissement par son ID."""
        return db.session.get(Etablissement, etab_id)

    @staticmethod
    def desactiver(etab_id: int):
        """Désactive un établissement."""
        etablissement = db.session.get(Etablissement, etab_id)
        if etablissement:
            etablissement.actif = False
            db.session.commit()
