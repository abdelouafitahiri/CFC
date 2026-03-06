"""
Service Inscription — logique métier des inscriptions.
Inscription Service — registration business logic.

Implémente toutes les transitions du cycle de vie :
    PRE_INSCRIPTION → DOSSIER_SOUMIS → EN_COURS_VALIDATION → ACCEPTEE → INSCRIT
                                                            → REFUSEE
"""

from app.extensions import db
from app.models.inscription import Inscription
from app.models.formation import Formation
from app.models.enums import EtatFormation, EtatInscription
from app.services.notification_service import NotificationService


class InscriptionService:
    """Service de gestion des inscriptions."""

    @staticmethod
    def preinscrire(candidat_id: int, formation_id: int) -> Inscription:
        """
        Crée une pré-inscription pour un candidat à une formation.
        (Scénario B — étape 1)

        Vérifications :
            1. La formation est publiée
            2. La période d'inscription est ouverte
            3. Le candidat n'est pas déjà inscrit
            4. Il reste des places

        Args:
            candidat_id: ID du candidat
            formation_id: ID de la formation

        Returns:
            Inscription créée

        Raises:
            ValueError: Si les conditions ne sont pas remplies
        """
        formation = db.session.get(Formation, formation_id)
        if not formation:
            raise ValueError("Formation non trouvée.")

        # Vérification 1 : formation publiée
        if not formation.est_publiee:
            raise ValueError("La formation n'est pas publiée.")

        # Vérification 2 : période d'inscription ouverte
        if not formation.inscriptions_ouvertes:
            raise ValueError("Les inscriptions ne sont pas ouvertes pour cette formation.")

        # Vérification 3 : pas déjà inscrit
        existante = Inscription.query.filter_by(
            candidat_id=candidat_id,
            formation_id=formation_id
        ).first()
        if existante:
            raise ValueError("Vous êtes déjà inscrit à cette formation.")

        # Vérification 4 : places disponibles
        if formation.places_restantes is not None and formation.places_restantes <= 0:
            raise ValueError("Il n'y a plus de places disponibles.")

        # Créer la pré-inscription
        inscription = Inscription(
            candidat_id=candidat_id,
            formation_id=formation_id,
            etat=EtatInscription.PRE_INSCRIPTION
        )

        db.session.add(inscription)
        db.session.commit()

        return inscription

    @staticmethod
    def soumettre_dossier(inscription_id: int) -> Inscription:
        """
        Soumet le dossier d'inscription (avec les documents).
        (Scénario B — étape 2)

        Passe l'état de PRE_INSCRIPTION à DOSSIER_SOUMIS.
        Envoie une notification à l'admin d'établissement.
        """
        inscription = db.session.get(Inscription, inscription_id)
        if not inscription:
            raise ValueError("Inscription non trouvée.")

        inscription.soumettre_dossier()
        db.session.commit()

        # Notification à l'admin d'établissement
        NotificationService.notifier_dossier_soumis(inscription)

        return inscription

    @staticmethod
    def passer_en_validation(inscription_id: int) -> Inscription:
        """Passe le dossier en cours de validation."""
        inscription = db.session.get(Inscription, inscription_id)
        if not inscription:
            raise ValueError("Inscription non trouvée.")

        inscription.passer_en_validation()
        db.session.commit()

        return inscription

    @staticmethod
    def accepter_inscription(inscription_id: int, commentaire: str = None) -> Inscription:
        """
        Accepte une inscription.
        (Scénario C — branche accepter)

        Envoie une notification au candidat.
        """
        inscription = db.session.get(Inscription, inscription_id)
        if not inscription:
            raise ValueError("Inscription non trouvée.")

        inscription.accepter(commentaire)
        db.session.commit()

        # Notification au candidat
        NotificationService.notifier_decision(inscription)

        return inscription

    @staticmethod
    def refuser_inscription(inscription_id: int, motif: str) -> Inscription:
        """
        Refuse une inscription.
        (Scénario C — branche refuser)

        Envoie une notification au candidat.
        """
        inscription = db.session.get(Inscription, inscription_id)
        if not inscription:
            raise ValueError("Inscription non trouvée.")

        inscription.refuser(motif)
        db.session.commit()

        # Notification au candidat
        NotificationService.notifier_decision(inscription)

        return inscription

    @staticmethod
    def confirmer_inscription(inscription_id: int) -> Inscription:
        """Confirme l'inscription finale (ACCEPTEE → INSCRIT)."""
        inscription = db.session.get(Inscription, inscription_id)
        if not inscription:
            raise ValueError("Inscription non trouvée.")

        inscription.confirmer_inscription()
        db.session.commit()

        return inscription

    @staticmethod
    def lister_par_formation(formation_id: int, etat: EtatInscription = None) -> list[Inscription]:
        """Liste les inscriptions d'une formation, éventuellement filtrées par état."""
        query = Inscription.query.filter_by(formation_id=formation_id)
        if etat:
            query = query.filter_by(etat=etat)
        return query.order_by(Inscription.date_preinscription.desc()).all()

    @staticmethod
    def lister_par_candidat(candidat_id: int) -> list[Inscription]:
        """Liste toutes les inscriptions d'un candidat."""
        return Inscription.query.filter_by(
            candidat_id=candidat_id
        ).order_by(Inscription.date_preinscription.desc()).all()

    @staticmethod
    def lister_dossiers_a_valider(etablissement_id: int) -> list[Inscription]:
        """
        Liste les dossiers soumis en attente de validation
        pour un établissement donné.
        """
        return Inscription.query.join(Formation).filter(
            Formation.etablissement_id == etablissement_id,
            Inscription.etat.in_([
                EtatInscription.DOSSIER_SOUMIS,
                EtatInscription.EN_COURS_VALIDATION
            ])
        ).order_by(Inscription.date_soumission.asc()).all()
