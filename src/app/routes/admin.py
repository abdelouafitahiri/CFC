"""
Routes Admin — Super Admin et Admin d'établissement.
Admin Routes — Super Admin and Institution Admin.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.decorators import super_admin_required, admin_etablissement_required
from app.services.etablissement_service import EtablissementService
from app.services.utilisateur_service import UtilisateurService
from app.services.formation_service import FormationService
from app.services.inscription_service import InscriptionService
from app.models.enums import RoleType, EtatInscription

admin_bp = Blueprint('admin', __name__)


# ════════════════════════════════════════════════════
#  SUPER ADMIN
# ════════════════════════════════════════════════════

@admin_bp.route('/dashboard')
@super_admin_required
def dashboard():
    """Tableau de bord Super Admin — vision globale."""
    etablissements = EtablissementService.lister_tous()
    return render_template('admin/dashboard.html', etablissements=etablissements)


@admin_bp.route('/etablissements')
@super_admin_required
def lister_etablissements():
    """Gestion des établissements."""
    etablissements = EtablissementService.lister_tous()
    return render_template('admin/etablissements.html', etablissements=etablissements)


@admin_bp.route('/etablissements/creer', methods=['GET', 'POST'])
@super_admin_required
def creer_etablissement():
    """Créer un établissement."""
    if request.method == 'POST':
        try:
            EtablissementService.creer_etablissement(
                nom=request.form['nom'],
                code=request.form['code'],
                description=request.form.get('description', ''),
                adresse=request.form.get('adresse', ''),
                telephone=request.form.get('telephone', ''),
                email=request.form.get('email', ''),
                site_web=request.form.get('site_web', '')
            )
            flash('Établissement créé avec succès.', 'success')
            return redirect(url_for('admin.lister_etablissements'))
        except ValueError as e:
            flash(str(e), 'danger')

    return render_template('admin/creer_etablissement.html')


@admin_bp.route('/etablissements/<int:etab_id>/modifier', methods=['GET', 'POST'])
@super_admin_required
def modifier_etablissement(etab_id):
    """Modifier un établissement."""
    etablissement = EtablissementService.obtenir_par_id(etab_id)
    if not etablissement:
        flash('Établissement non trouvé.', 'danger')
        return redirect(url_for('admin.lister_etablissements'))

    if request.method == 'POST':
        try:
            EtablissementService.modifier_etablissement(
                etab_id,
                nom=request.form['nom'],
                description=request.form.get('description', ''),
                adresse=request.form.get('adresse', ''),
                telephone=request.form.get('telephone', ''),
                email=request.form.get('email', ''),
                site_web=request.form.get('site_web', '')
            )
            flash('Établissement modifié avec succès.', 'success')
            return redirect(url_for('admin.lister_etablissements'))
        except ValueError as e:
            flash(str(e), 'danger')

    return render_template('admin/modifier_etablissement.html', etablissement=etablissement)


@admin_bp.route('/utilisateurs')
@super_admin_required
def lister_utilisateurs():
    """Gestion des utilisateurs (Super Admin)."""
    from app.models.utilisateur import Utilisateur
    utilisateurs = Utilisateur.query.order_by(Utilisateur.nom).all()
    return render_template('admin/utilisateurs.html', utilisateurs=utilisateurs)


@admin_bp.route('/utilisateurs/creer-admin', methods=['GET', 'POST'])
@super_admin_required
def creer_admin_etablissement():
    """Créer un admin d'établissement."""
    etablissements = EtablissementService.lister_tous()

    if request.method == 'POST':
        try:
            UtilisateurService.creer_utilisateur(
                nom=request.form['nom'],
                prenom=request.form['prenom'],
                email=request.form['email'],
                mot_de_passe=request.form['mot_de_passe'],
                role_type=RoleType.ADMIN_ETABLISSEMENT,
                etablissement_id=int(request.form['etablissement_id'])
            )
            flash('Admin d\'établissement créé avec succès.', 'success')
            return redirect(url_for('admin.lister_utilisateurs'))
        except ValueError as e:
            flash(str(e), 'danger')

    return render_template('admin/creer_admin.html', etablissements=etablissements)


# ════════════════════════════════════════════════════
#  ADMIN D'ÉTABLISSEMENT
# ════════════════════════════════════════════════════

@admin_bp.route('/etablissement/dashboard')
@admin_etablissement_required
def dashboard_etablissement():
    """Tableau de bord Admin d'établissement."""
    etab_id = current_user.etablissement_id
    if current_user.is_super_admin and not etab_id:
        return redirect(url_for('admin.dashboard'))

    formations = FormationService.lister_par_etablissement(etab_id)
    dossiers_en_attente = InscriptionService.lister_dossiers_a_valider(etab_id)

    return render_template('admin/dashboard_etablissement.html',
                           formations=formations,
                           dossiers_en_attente=dossiers_en_attente)


@admin_bp.route('/etablissement/formations')
@admin_etablissement_required
def formations_etablissement():
    """Liste des formations de l'établissement."""
    etab_id = current_user.etablissement_id
    formations = FormationService.lister_par_etablissement(etab_id)
    return render_template('admin/formations_etablissement.html', formations=formations)


@admin_bp.route('/etablissement/formations/creer', methods=['GET', 'POST'])
@admin_etablissement_required
def creer_formation():
    """Créer une formation."""
    if request.method == 'POST':
        try:
            FormationService.creer_formation(
                intitule=request.form['intitule'],
                etablissement_id=current_user.etablissement_id,
                description=request.form.get('description', ''),
                objectifs=request.form.get('objectifs', ''),
                conditions_admission=request.form.get('conditions_admission', ''),
                duree=request.form.get('duree', ''),
                frais_inscription=float(request.form.get('frais_inscription', 0)),
                nombre_places=int(request.form.get('nombre_places', 0)) or None
            )
            flash('Formation créée avec succès (état: Brouillon).', 'success')
            return redirect(url_for('admin.formations_etablissement'))
        except ValueError as e:
            flash(str(e), 'danger')

    return render_template('admin/creer_formation.html')


@admin_bp.route('/etablissement/formations/<int:formation_id>/publier', methods=['POST'])
@admin_etablissement_required
def publier_formation(formation_id):
    """Publier une formation (BROUILLON → PUBLIEE)."""
    try:
        formation = FormationService.obtenir_par_id(formation_id)
        if formation.etablissement_id != current_user.etablissement_id:
            flash('Accès interdit.', 'danger')
            return redirect(url_for('admin.formations_etablissement'))

        FormationService.publier_formation(formation_id)
        flash('Formation publiée avec succès.', 'success')
    except ValueError as e:
        flash(str(e), 'danger')

    return redirect(url_for('admin.formations_etablissement'))


@admin_bp.route('/etablissement/formations/<int:formation_id>/archiver', methods=['POST'])
@admin_etablissement_required
def archiver_formation(formation_id):
    """Archiver une formation."""
    try:
        formation = FormationService.obtenir_par_id(formation_id)
        if formation.etablissement_id != current_user.etablissement_id:
            flash('Accès interdit.', 'danger')
            return redirect(url_for('admin.formations_etablissement'))

        FormationService.archiver_formation(formation_id)
        flash('Formation archivée avec succès.', 'success')
    except ValueError as e:
        flash(str(e), 'danger')

    return redirect(url_for('admin.formations_etablissement'))


# ── Validation des inscriptions (Scénario C) ──

@admin_bp.route('/etablissement/inscriptions')
@admin_etablissement_required
def dossiers_a_valider():
    """Liste des dossiers en attente de validation."""
    etab_id = current_user.etablissement_id
    dossiers = InscriptionService.lister_dossiers_a_valider(etab_id)
    return render_template('admin/dossiers_validation.html', dossiers=dossiers)


@admin_bp.route('/etablissement/inscriptions/<int:inscription_id>')
@admin_etablissement_required
def detail_inscription(inscription_id):
    """Détail d'un dossier d'inscription."""
    from app.models.inscription import Inscription
    from app.extensions import db

    inscription = db.session.get(Inscription, inscription_id)
    if not inscription:
        flash('Inscription non trouvée.', 'danger')
        return redirect(url_for('admin.dossiers_a_valider'))

    # Vérifier que l'admin gère le bon établissement
    if inscription.formation.etablissement_id != current_user.etablissement_id:
        if not current_user.is_super_admin:
            flash('Accès interdit.', 'danger')
            return redirect(url_for('admin.dossiers_a_valider'))

    return render_template('admin/detail_inscription.html', inscription=inscription)


@admin_bp.route('/etablissement/inscriptions/<int:inscription_id>/valider', methods=['POST'])
@admin_etablissement_required
def valider_inscription(inscription_id):
    """
    Valide ou refuse une inscription (Scénario C).
    Le formulaire POST envoie 'action' = 'accepter' ou 'refuser'.
    """
    action = request.form.get('action')
    motif = request.form.get('motif', '')
    commentaire = request.form.get('commentaire', '')

    try:
        # D'abord passer en validation si nécessaire
        from app.models.inscription import Inscription
        from app.extensions import db
        inscription = db.session.get(Inscription, inscription_id)

        if inscription.etat == EtatInscription.DOSSIER_SOUMIS:
            InscriptionService.passer_en_validation(inscription_id)

        if action == 'accepter':
            InscriptionService.accepter_inscription(inscription_id, commentaire)
            flash('Inscription acceptée.', 'success')
        elif action == 'refuser':
            if not motif:
                flash('Le motif de refus est obligatoire.', 'danger')
                return redirect(url_for('admin.detail_inscription', inscription_id=inscription_id))
            InscriptionService.refuser_inscription(inscription_id, motif)
            flash('Inscription refusée.', 'info')
        else:
            flash('Action non reconnue.', 'danger')
    except ValueError as e:
        flash(str(e), 'danger')

    return redirect(url_for('admin.dossiers_a_valider'))
