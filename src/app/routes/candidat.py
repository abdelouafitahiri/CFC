"""
Routes Candidat — espace candidat/étudiant.
Candidate Routes — candidate/student area.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.decorators import candidat_required
from app.services.inscription_service import InscriptionService
from app.services.formation_service import FormationService
from app.services.document_service import DocumentService
from app.services.notification_service import NotificationService

candidat_bp = Blueprint('candidat', __name__)


@candidat_bp.route('/dashboard')
@candidat_required
def dashboard():
    """Tableau de bord candidat."""
    inscriptions = InscriptionService.lister_par_candidat(current_user.id)
    nb_notifs = NotificationService.compter_non_lues(current_user.id)
    return render_template('candidat/dashboard.html',
                           inscriptions=inscriptions,
                           nb_notifications=nb_notifs)


@candidat_bp.route('/preinscrire/<int:formation_id>', methods=['POST'])
@candidat_required
def preinscrire(formation_id):
    """
    Pré-inscription à une formation (Scénario B — étape 1).
    """
    try:
        inscription = InscriptionService.preinscrire(current_user.id, formation_id)
        flash('Pré-inscription réussie ! Veuillez soumettre votre dossier.', 'success')
        return redirect(url_for('candidat.mon_dossier', inscription_id=inscription.id))
    except ValueError as e:
        flash(str(e), 'danger')
        return redirect(url_for('main.detail_formation', formation_id=formation_id))


@candidat_bp.route('/inscriptions/<int:inscription_id>/dossier', methods=['GET', 'POST'])
@candidat_required
def mon_dossier(inscription_id):
    """
    Gestion du dossier d'inscription (Scénario B — étape 2).
    Upload des documents et soumission du dossier.
    """
    from app.models.inscription import Inscription
    from app.extensions import db

    inscription = db.session.get(Inscription, inscription_id)
    if not inscription or inscription.candidat_id != current_user.id:
        flash('Inscription non trouvée.', 'danger')
        return redirect(url_for('candidat.dashboard'))

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'upload':
            # Upload d'un document
            fichier = request.files.get('document')
            type_doc = request.form.get('type_document', '')

            try:
                DocumentService.sauvegarder_document(fichier, inscription_id, type_doc)
                flash('Document ajouté avec succès.', 'success')
            except ValueError as e:
                flash(str(e), 'danger')

        elif action == 'soumettre':
            # Soumettre le dossier
            try:
                InscriptionService.soumettre_dossier(inscription_id)
                flash('Dossier soumis avec succès ! Vous serez notifié de la décision.', 'success')
                return redirect(url_for('candidat.dashboard'))
            except ValueError as e:
                flash(str(e), 'danger')

    documents = DocumentService.lister_par_inscription(inscription_id)
    return render_template('candidat/dossier.html',
                           inscription=inscription, documents=documents)


@candidat_bp.route('/inscriptions/<int:inscription_id>/confirmer', methods=['POST'])
@candidat_required
def confirmer_inscription(inscription_id):
    """Confirme l'inscription finale (ACCEPTEE → INSCRIT)."""
    try:
        InscriptionService.confirmer_inscription(inscription_id)
        flash('Inscription confirmée ! Vous êtes maintenant inscrit.', 'success')
    except ValueError as e:
        flash(str(e), 'danger')

    return redirect(url_for('candidat.dashboard'))


@candidat_bp.route('/documents/<int:document_id>/supprimer', methods=['POST'])
@candidat_required
def supprimer_document(document_id):
    """Supprime un document du dossier."""
    from app.models.document import Document
    from app.extensions import db

    document = db.session.get(Document, document_id)
    if document and document.inscription.candidat_id == current_user.id:
        inscription_id = document.inscription_id
        DocumentService.supprimer_document(document_id)
        flash('Document supprimé.', 'info')
        return redirect(url_for('candidat.mon_dossier', inscription_id=inscription_id))

    flash('Document non trouvé.', 'danger')
    return redirect(url_for('candidat.dashboard'))
