"""
Routes Formation — affichage public des formations.
Formation Routes — public formation display.
"""

from flask import Blueprint, render_template, request
from app.services.formation_service import FormationService
from app.services.etablissement_service import EtablissementService

formation_bp = Blueprint('formation', __name__)


@formation_bp.route('/')
def liste():
    """Liste des formations publiées."""
    etablissement_id = request.args.get('etablissement', type=int)
    formations = FormationService.lister_catalogue(etablissement_id)
    etablissements = EtablissementService.lister_tous()
    return render_template('formations/liste.html',
                           formations=formations,
                           etablissements=etablissements)


@formation_bp.route('/<int:formation_id>')
def detail(formation_id):
    """Détail d'une formation."""
    formation = FormationService.obtenir_par_id(formation_id)
    if not formation:
        return render_template('errors/404.html'), 404
    return render_template('formations/detail.html', formation=formation)
