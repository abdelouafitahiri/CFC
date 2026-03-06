"""
Tâches planifiées (Scheduler / Cron Jobs).
Scheduled Tasks (Scheduler / Cron Jobs).

Scénario D : fermeture automatique des inscriptions à la date de fin.
"""

from datetime import datetime, timezone
from flask import current_app


def register_jobs(scheduler):
    """Enregistre les tâches planifiées."""

    @scheduler.task('cron', id='fermeture_auto_inscriptions', hour=0, minute=0)
    def fermeture_automatique_inscriptions():
        """
        Job planifié (Scénario D) :
        Exécuté chaque jour à minuit.

        1. Recherche les périodes d'inscription expirées encore ouvertes
        2. Ferme chaque période
        3. Refuse les pré-inscriptions incomplètes (dossier non soumis)
        4. Notifie les candidats, coordinateurs et admins
        5. Journalise les résultats
        """
        with scheduler.app.app_context():
            from app.extensions import db
            from app.models.periode_inscription import PeriodeInscription
            from app.models.inscription import Inscription
            from app.models.enums import EtatInscription
            from app.services.notification_service import NotificationService

            maintenant = datetime.now(timezone.utc)
            app = scheduler.app

            app.logger.info("[SCHEDULER] Début de la vérification des fermetures automatiques.")

            # 1. Trouver les périodes expirées encore ouvertes
            periodes_expirees = PeriodeInscription.query.filter(
                PeriodeInscription.inscriptions_ouvertes == True,
                PeriodeInscription.date_fermeture < maintenant
            ).all()

            compteur = 0
            for periode in periodes_expirees:
                formation = periode.formation

                # 2. Fermer la période
                periode.fermer()

                # 3. Refuser les pré-inscriptions incomplètes
                inscriptions_incompletes = Inscription.query.filter_by(
                    formation_id=formation.id,
                    etat=EtatInscription.PRE_INSCRIPTION
                ).all()

                for insc in inscriptions_incompletes:
                    insc.refuser("Fermeture automatique : dossier non soumis dans les délais.")

                    # 4a. Notifier le candidat
                    NotificationService.notifier_decision(insc)

                # 4b. Notifier coordinateurs et admins
                NotificationService.notifier_fermeture_inscriptions(formation)

                compteur += 1
                app.logger.info(
                    f"[SCHEDULER] Formation '{formation.intitule}' : "
                    f"inscriptions fermées, {len(inscriptions_incompletes)} pré-inscriptions refusées."
                )

            db.session.commit()

            # 5. Log final
            app.logger.info(
                f"[SCHEDULER] Fermeture automatique terminée : "
                f"{compteur} formation(s) traitée(s)."
            )
