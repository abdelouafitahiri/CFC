"""
Routes principales — accueil, catalogue public.
Main Routes — home, public catalog.
"""

from flask import Blueprint, render_template, request
from app.services.formation_service import FormationService
from app.services.etablissement_service import EtablissementService

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Page d'accueil."""
    formations = FormationService.lister_catalogue()
    etablissements = EtablissementService.lister_tous()
    return render_template('main/index.html',
                           formations=formations,
                           etablissements=etablissements)


@main_bp.route('/catalogue')
def catalogue():
    """Catalogue des formations publiées."""
    etablissement_id = request.args.get('etablissement', type=int)
    formations = FormationService.lister_catalogue(etablissement_id)
    etablissements = EtablissementService.lister_tous()
    return render_template('main/catalogue.html',
                           formations=formations,
                           etablissements=etablissements,
                           filtre_etablissement=etablissement_id)


@main_bp.route('/formation/<int:formation_id>')
def detail_formation(formation_id):
    """Détail d'une formation."""
    formation = FormationService.obtenir_par_id(formation_id)
    if not formation:
        return render_template('errors/404.html'), 404
    return render_template('main/detail_formation.html', formation=formation)
