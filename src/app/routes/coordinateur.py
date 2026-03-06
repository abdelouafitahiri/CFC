"""
Routes Coordinateur — gestion des inscriptions d'une formation.
Coordinator Routes — training registration management.
"""

from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.decorators import coordinateur_required
from app.extensions import db
from app.models.formation import Formation
from app.models.periode_inscription import PeriodeInscription
from app.services.formation_service import FormationService
from app.services.inscription_service import InscriptionService
from app.services.notification_service import NotificationService
from app.models.enums import EtatFormation

coordinateur_bp = Blueprint('coordinateur', __name__)


@coordinateur_bp.route('/dashboard')
@coordinateur_required
def dashboard():
    """Tableau de bord coordinateur."""
    formations = FormationService.lister_par_coordinateur(current_user.id)
    return render_template('coordinateur/dashboard.html', formations=formations)


@coordinateur_bp.route('/formations/<int:formation_id>')
@coordinateur_required
def detail_formation(formation_id):
    """Détail d'une formation coordonnée."""
    formation = FormationService.obtenir_par_id(formation_id)
    if not formation or current_user not in formation.coordinateurs:
        if not current_user.is_super_admin:
            flash('Accès interdit.', 'danger')
            return redirect(url_for('coordinateur.dashboard'))

    inscriptions = InscriptionService.lister_par_formation(formation_id)
    return render_template('coordinateur/detail_formation.html',
                           formation=formation, inscriptions=inscriptions)


@coordinateur_bp.route('/formations/<int:formation_id>/ouvrir-inscriptions', methods=['GET', 'POST'])
@coordinateur_required
def ouvrir_inscriptions(formation_id):
    """
    Ouvrir les inscriptions d'une formation (Scénario A).

    Le coordinateur définit les dates d'ouverture et de fermeture,
    puis active l'état "Inscriptions ouvertes".
    """
    formation = FormationService.obtenir_par_id(formation_id)
    if not formation or current_user not in formation.coordinateurs:
        if not current_user.is_super_admin:
            flash('Accès interdit.', 'danger')
            return redirect(url_for('coordinateur.dashboard'))

    # Vérifier que la formation est publiée
    if not formation.est_publiee:
        flash('La formation doit être publiée pour ouvrir les inscriptions.', 'warning')
        return redirect(url_for('coordinateur.detail_formation', formation_id=formation_id))

    if request.method == 'POST':
        try:
            date_ouverture = datetime.strptime(
                request.form['date_ouverture'], '%Y-%m-%dT%H:%M'
            )
            date_fermeture = datetime.strptime(
                request.form['date_fermeture'], '%Y-%m-%dT%H:%M'
            )

            if date_fermeture <= date_ouverture:
                flash('La date de fermeture doit être postérieure à la date d\'ouverture.', 'danger')
                return render_template('coordinateur/ouvrir_inscriptions.html',
                                       formation=formation)

            # Créer ou mettre à jour la période d'inscription
            if formation.periode_inscription:
                formation.periode_inscription.date_ouverture = date_ouverture
                formation.periode_inscription.date_fermeture = date_fermeture
                formation.periode_inscription.ouvrir()
            else:
                periode = PeriodeInscription(
                    formation_id=formation.id,
                    date_ouverture=date_ouverture,
                    date_fermeture=date_fermeture,
                    inscriptions_ouvertes=True
                )
                db.session.add(periode)

            db.session.commit()

            # Notifications
            NotificationService.notifier_ouverture_inscriptions(formation)

            flash('Inscriptions ouvertes avec succès !', 'success')
            return redirect(url_for('coordinateur.detail_formation', formation_id=formation_id))
        except Exception as e:
            flash(str(e), 'danger')

    return render_template('coordinateur/ouvrir_inscriptions.html', formation=formation)


@coordinateur_bp.route('/formations/<int:formation_id>/fermer-inscriptions', methods=['POST'])
@coordinateur_required
def fermer_inscriptions(formation_id):
    """Fermer manuellement les inscriptions d'une formation."""
    formation = FormationService.obtenir_par_id(formation_id)
    if not formation or current_user not in formation.coordinateurs:
        if not current_user.is_super_admin:
            flash('Accès interdit.', 'danger')
            return redirect(url_for('coordinateur.dashboard'))

    if formation.periode_inscription:
        formation.periode_inscription.fermer()
        db.session.commit()

        NotificationService.notifier_fermeture_inscriptions(formation)
        flash('Inscriptions fermées.', 'info')
    else:
        flash('Aucune période d\'inscription à fermer.', 'warning')

    return redirect(url_for('coordinateur.detail_formation', formation_id=formation_id))
