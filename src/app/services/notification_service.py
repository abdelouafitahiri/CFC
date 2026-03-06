"""
Service Notification — envoi de notifications système et email.
Notification Service — system and email notifications.
"""

from flask import current_app
from app.extensions import db, mail
from app.models.notification import Notification
from app.models.enums import TypeNotification, RoleType
from flask_mail import Message


class NotificationService:
    """Service de gestion des notifications."""

    @staticmethod
    def creer_notification(destinataire_id: int, type_notif: TypeNotification,
                           titre: str, message: str, envoyer_email: bool = True) -> Notification:
        """
        Crée une notification système et envoie optionnellement un email.

        Args:
            destinataire_id: ID de l'utilisateur destinataire
            type_notif: Type de notification
            titre: Titre de la notification
            message: Corps du message
            envoyer_email: Envoyer aussi par email (défaut: True)
        """
        notification = Notification(
            destinataire_id=destinataire_id,
            type=type_notif,
            titre=titre,
            message=message
        )

        db.session.add(notification)
        db.session.commit()

        # Envoi email (en mode silencieux en cas d'erreur)
        if envoyer_email:
            NotificationService._envoyer_email(destinataire_id, titre, message)

        return notification

    @staticmethod
    def _envoyer_email(destinataire_id: int, sujet: str, corps: str):
        """Envoie un email à l'utilisateur."""
        try:
            from app.models.utilisateur import Utilisateur
            utilisateur = db.session.get(Utilisateur, destinataire_id)
            if utilisateur and utilisateur.email:
                msg = Message(
                    subject=f"[CFC] {sujet}",
                    recipients=[utilisateur.email],
                    body=corps
                )
                mail.send(msg)
        except Exception as e:
            current_app.logger.error(f"Erreur envoi email: {e}")

    @staticmethod
    def notifier_ouverture_inscriptions(formation):
        """
        Notifie l'ouverture des inscriptions d'une formation.
        (Scénario A)
        """
        titre = f"Inscriptions ouvertes : {formation.intitule}"
        message = (
            f"Les inscriptions pour la formation '{formation.intitule}' "
            f"sont ouvertes du {formation.periode_inscription.date_ouverture.strftime('%d/%m/%Y')} "
            f"au {formation.periode_inscription.date_fermeture.strftime('%d/%m/%Y')}.\n\n"
            f"Établissement : {formation.etablissement.nom}"
        )

        # Notifier tous les candidats actifs (notification système uniquement)
        from app.models.utilisateur import Utilisateur
        from app.models.role import Role
        candidats = Utilisateur.query.join(Utilisateur.roles).filter(
            Role.type == RoleType.CANDIDAT, Utilisateur.actif == True
        ).all()

        for candidat in candidats:
            NotificationService.creer_notification(
                candidat.id, TypeNotification.OUVERTURE_INSCRIPTIONS,
                titre, message, envoyer_email=False
            )

    @staticmethod
    def notifier_fermeture_inscriptions(formation):
        """
        Notifie la fermeture des inscriptions d'une formation.
        (Scénario D)
        """
        titre = f"Inscriptions fermées : {formation.intitule}"
        message = (
            f"Les inscriptions pour la formation '{formation.intitule}' sont maintenant fermées."
        )

        # Notifier les coordinateurs
        for coord in formation.coordinateurs:
            NotificationService.creer_notification(
                coord.id, TypeNotification.FERMETURE_INSCRIPTIONS,
                titre, message, envoyer_email=True
            )

        # Notifier les admins de l'établissement
        from app.services.utilisateur_service import UtilisateurService
        admins = UtilisateurService.lister_admins_etablissement(formation.etablissement_id)
        for admin in admins:
            NotificationService.creer_notification(
                admin.id, TypeNotification.FERMETURE_INSCRIPTIONS,
                titre, message, envoyer_email=True
            )

    @staticmethod
    def notifier_dossier_soumis(inscription):
        """
        Notifie l'admin d'établissement qu'un dossier a été soumis.
        (Scénario B)
        """
        titre = f"Nouveau dossier soumis : {inscription.formation.intitule}"
        message = (
            f"Le candidat {inscription.candidat.nom_complet} a soumis son dossier "
            f"pour la formation '{inscription.formation.intitule}'.\n"
            f"Merci de procéder à la validation."
        )

        from app.services.utilisateur_service import UtilisateurService
        admins = UtilisateurService.lister_admins_etablissement(
            inscription.formation.etablissement_id
        )
        for admin in admins:
            NotificationService.creer_notification(
                admin.id, TypeNotification.DOSSIER_DEPOSE,
                titre, message, envoyer_email=True
            )

    @staticmethod
    def notifier_decision(inscription):
        """
        Notifie le candidat de la décision sur son inscription.
        (Scénario C)
        """
        from app.models.enums import EtatInscription

        if inscription.etat == EtatInscription.ACCEPTEE:
            titre = f"Inscription acceptée : {inscription.formation.intitule}"
            message = (
                f"Félicitations ! Votre candidature pour la formation "
                f"'{inscription.formation.intitule}' a été acceptée.\n"
                f"Veuillez confirmer votre inscription."
            )
            type_notif = TypeNotification.INSCRIPTION_ACCEPTEE
        elif inscription.etat == EtatInscription.REFUSEE:
            titre = f"Inscription refusée : {inscription.formation.intitule}"
            message = (
                f"Votre candidature pour la formation "
                f"'{inscription.formation.intitule}' n'a pas été retenue.\n"
                f"Motif : {inscription.motif_refus or 'Non précisé'}"
            )
            type_notif = TypeNotification.INSCRIPTION_REFUSEE
        else:
            return

        NotificationService.creer_notification(
            inscription.candidat_id, type_notif,
            titre, message, envoyer_email=True
        )

    @staticmethod
    def lister_notifications(utilisateur_id: int, non_lues_seulement: bool = False):
        """Liste les notifications d'un utilisateur."""
        query = Notification.query.filter_by(destinataire_id=utilisateur_id)
        if non_lues_seulement:
            query = query.filter_by(lue=False)
        return query.order_by(Notification.date_creation.desc()).all()

    @staticmethod
    def marquer_lue(notification_id: int):
        """Marque une notification comme lue."""
        notification = db.session.get(Notification, notification_id)
        if notification:
            notification.marquer_lue()
            db.session.commit()

    @staticmethod
    def compter_non_lues(utilisateur_id: int) -> int:
        """Compte les notifications non lues d'un utilisateur."""
        return Notification.query.filter_by(
            destinataire_id=utilisateur_id, lue=False
        ).count()
