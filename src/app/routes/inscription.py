"""
Routes Inscription — gestion des inscriptions (vues intermédiaires).
Inscription Routes — registration management.
"""

from flask import Blueprint, render_template
from flask_login import login_required

inscription_bp = Blueprint('inscription', __name__)


@inscription_bp.route('/<int:inscription_id>')
@login_required
def detail(inscription_id):
    """Détail d'une inscription."""
    from app.models.inscription import Inscription
    from app.extensions import db
    from flask_login import current_user

    inscription = db.session.get(Inscription, inscription_id)
    if not inscription:
        return render_template('errors/404.html'), 404

    # Vérifier l'accès : candidat propriétaire, admin établissement, ou super admin
    if (inscription.candidat_id != current_user.id
            and not current_user.is_super_admin
            and not (current_user.is_admin_etablissement
                     and current_user.etablissement_id == inscription.formation.etablissement_id)):
        return render_template('errors/403.html'), 403

    return render_template('inscriptions/detail.html', inscription=inscription)
