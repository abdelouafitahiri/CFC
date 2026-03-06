"""
Factory de l'application Flask CFC.
Flask CFC Application Factory.

Crée et configure l'instance Flask avec toutes les extensions,
blueprints, et tâches planifiées.
"""

import os
from flask import Flask
from config import config


def create_app(config_name=None):
    """
    Crée l'application Flask.
    Creates the Flask application.

    Args:
        config_name: Nom de la configuration ('development', 'production', 'testing')
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__,
                template_folder='templates',
                static_folder='static')

    app.config.from_object(config[config_name])

    # ── Initialiser les extensions ──
    _register_extensions(app)

    # ── Enregistrer les blueprints ──
    _register_blueprints(app)

    # ── Enregistrer les commandes CLI ──
    _register_commands(app)

    # ── Créer le dossier uploads ──
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    return app


def _register_extensions(app):
    """Initialise toutes les extensions Flask."""
    from app.extensions import db, migrate, login_manager, mail, bcrypt, csrf, scheduler

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    mail.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    # Scheduler (tâches planifiées)
    if not app.config.get('TESTING'):
        scheduler.init_app(app)
        from app.scheduler import register_jobs
        register_jobs(scheduler)
        scheduler.start()

    # Callback Flask-Login : charger l'utilisateur depuis la session
    from app.models.utilisateur import Utilisateur

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Utilisateur, int(user_id))


def _register_blueprints(app):
    """Enregistre tous les blueprints (routes)."""
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.admin import admin_bp
    from app.routes.formation import formation_bp
    from app.routes.inscription import inscription_bp
    from app.routes.candidat import candidat_bp
    from app.routes.coordinateur import coordinateur_bp
    from app.routes.notification import notification_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(formation_bp, url_prefix='/formations')
    app.register_blueprint(inscription_bp, url_prefix='/inscriptions')
    app.register_blueprint(candidat_bp, url_prefix='/candidat')
    app.register_blueprint(coordinateur_bp, url_prefix='/coordinateur')
    app.register_blueprint(notification_bp, url_prefix='/notifications')


def _register_commands(app):
    """Enregistre les commandes CLI personnalisées."""
    from app.commands import init_db_command, seed_command

    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_command)
