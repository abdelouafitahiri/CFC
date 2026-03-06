"""
Routes d'authentification — inscription, connexion, déconnexion.
Authentication Routes — registration, login, logout.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.services.utilisateur_service import UtilisateurService
from app.models.enums import RoleType

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/inscription', methods=['GET', 'POST'])
def inscription():
    """Page d'inscription candidat."""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        nom = request.form.get('nom', '').strip()
        prenom = request.form.get('prenom', '').strip()
        email = request.form.get('email', '').strip()
        mot_de_passe = request.form.get('mot_de_passe', '')
        confirmation = request.form.get('confirmation', '')

        # Validations
        if not all([nom, prenom, email, mot_de_passe]):
            flash('Tous les champs sont obligatoires.', 'danger')
            return render_template('auth/inscription.html')

        if mot_de_passe != confirmation:
            flash('Les mots de passe ne correspondent pas.', 'danger')
            return render_template('auth/inscription.html')

        if len(mot_de_passe) < 6:
            flash('Le mot de passe doit contenir au moins 6 caractères.', 'danger')
            return render_template('auth/inscription.html')

        try:
            utilisateur = UtilisateurService.creer_utilisateur(
                nom=nom, prenom=prenom, email=email,
                mot_de_passe=mot_de_passe, role_type=RoleType.CANDIDAT
            )
            flash('Compte créé avec succès ! Vous pouvez vous connecter.', 'success')
            return redirect(url_for('auth.login'))
        except ValueError as e:
            flash(str(e), 'danger')

    return render_template('auth/inscription.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Page de connexion."""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        mot_de_passe = request.form.get('mot_de_passe', '')

        utilisateur = UtilisateurService.authentifier(email, mot_de_passe)
        if utilisateur:
            login_user(utilisateur)
            flash(f'Bienvenue, {utilisateur.prenom} !', 'success')

            # Redirection selon le rôle
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            if utilisateur.is_super_admin:
                return redirect(url_for('admin.dashboard'))
            elif utilisateur.is_admin_etablissement:
                return redirect(url_for('admin.dashboard_etablissement'))
            elif utilisateur.is_coordinateur:
                return redirect(url_for('coordinateur.dashboard'))
            else:
                return redirect(url_for('candidat.dashboard'))
        else:
            flash('Email ou mot de passe incorrect.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Déconnexion."""
    logout_user()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('main.index'))
