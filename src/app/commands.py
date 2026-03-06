"""
Commandes CLI personnalisées.
Custom CLI Commands.

Usage :
    flask init-db     # Crée les tables
    flask seed        # Insère les données initiales (rôles, permissions, super admin)
"""

import click
from flask.cli import with_appcontext
from app.extensions import db


@click.command('init-db')
@with_appcontext
def init_db_command():
    """Crée toutes les tables en base de données."""
    db.create_all()
    click.echo('✓ Base de données initialisée.')


@click.command('seed')
@with_appcontext
def seed_command():
    """
    Insère les données initiales :
    - Rôles (SUPER_ADMIN, ADMIN_ETABLISSEMENT, COORDINATEUR, CANDIDAT)
    - Permissions
    - Super Admin par défaut
    - Année universitaire
    """
    from app.models.role import Role
    from app.models.permission import Permission
    from app.models.utilisateur import Utilisateur
    from app.models.annee_universitaire import AnneeUniversitaire
    from app.models.enums import RoleType

    # ── Permissions ──
    permissions_data = [
        # Établissements
        ('ETABLISSEMENT_CREER', 'Créer un établissement'),
        ('ETABLISSEMENT_MODIFIER', 'Modifier un établissement'),
        ('ETABLISSEMENT_SUPPRIMER', 'Supprimer un établissement'),
        ('ETABLISSEMENT_VOIR', 'Voir les établissements'),
        # Formations
        ('FORMATION_CREER', 'Créer une formation'),
        ('FORMATION_MODIFIER', 'Modifier une formation'),
        ('FORMATION_PUBLIER', 'Publier une formation'),
        ('FORMATION_ARCHIVER', 'Archiver une formation'),
        ('FORMATION_VOIR', 'Voir les formations'),
        # Inscriptions
        ('INSCRIPTION_OUVRIR', 'Ouvrir les inscriptions'),
        ('INSCRIPTION_FERMER', 'Fermer les inscriptions'),
        ('INSCRIPTION_VALIDER', 'Valider une inscription'),
        ('INSCRIPTION_REFUSER', 'Refuser une inscription'),
        ('INSCRIPTION_PREINSCRIRE', 'Se pré-inscrire'),
        ('INSCRIPTION_SOUMETTRE', 'Soumettre un dossier'),
        ('INSCRIPTION_VOIR', 'Voir les inscriptions'),
        # Utilisateurs
        ('UTILISATEUR_CREER', 'Créer un utilisateur'),
        ('UTILISATEUR_MODIFIER', 'Modifier un utilisateur'),
        ('UTILISATEUR_DESACTIVER', 'Désactiver un utilisateur'),
        ('UTILISATEUR_VOIR', 'Voir les utilisateurs'),
        # Notifications
        ('NOTIFICATION_VOIR', 'Voir ses notifications'),
        # Configuration
        ('CONFIG_GERER', 'Gérer la configuration globale'),
        # Reporting
        ('REPORTING_VOIR', 'Voir les rapports'),
    ]

    permissions = {}
    for code, desc in permissions_data:
        perm = Permission.query.filter_by(code=code).first()
        if not perm:
            perm = Permission(code=code, description=desc)
            db.session.add(perm)
        permissions[code] = perm

    db.session.flush()

    # ── Rôles & attributions de permissions ──
    roles_data = {
        RoleType.SUPER_ADMIN: {
            'description': 'Super administrateur global',
            'permissions': list(permissions.keys())  # Toutes les permissions
        },
        RoleType.ADMIN_ETABLISSEMENT: {
            'description': 'Administrateur d\'établissement',
            'permissions': [
                'FORMATION_CREER', 'FORMATION_MODIFIER', 'FORMATION_PUBLIER',
                'FORMATION_ARCHIVER', 'FORMATION_VOIR',
                'INSCRIPTION_VALIDER', 'INSCRIPTION_REFUSER', 'INSCRIPTION_VOIR',
                'UTILISATEUR_VOIR', 'NOTIFICATION_VOIR', 'REPORTING_VOIR',
            ]
        },
        RoleType.COORDINATEUR: {
            'description': 'Coordinateur de formation',
            'permissions': [
                'FORMATION_VOIR',
                'INSCRIPTION_OUVRIR', 'INSCRIPTION_FERMER', 'INSCRIPTION_VOIR',
                'NOTIFICATION_VOIR',
            ]
        },
        RoleType.CANDIDAT: {
            'description': 'Candidat / étudiant',
            'permissions': [
                'FORMATION_VOIR',
                'INSCRIPTION_PREINSCRIRE', 'INSCRIPTION_SOUMETTRE', 'INSCRIPTION_VOIR',
                'NOTIFICATION_VOIR',
            ]
        },
    }

    roles = {}
    for role_type, data in roles_data.items():
        role = Role.query.filter_by(type=role_type).first()
        if not role:
            role = Role(type=role_type, description=data['description'])
            db.session.add(role)
        # Attribuer les permissions
        role.permissions = [permissions[code] for code in data['permissions']]
        roles[role_type] = role

    db.session.flush()

    # ── Super Admin par défaut ──
    admin_email = 'admin@cfc.usms.ac.ma'
    if not Utilisateur.query.filter_by(email=admin_email).first():
        admin = Utilisateur(
            nom='Admin',
            prenom='Super',
            email=admin_email
        )
        admin.mot_de_passe = 'admin123'  # À changer en production !
        admin.roles.append(roles[RoleType.SUPER_ADMIN])
        db.session.add(admin)
        click.echo(f'  → Super Admin créé : {admin_email} / admin123')

    # ── Année universitaire ──
    if not AnneeUniversitaire.query.filter_by(libelle='2025-2026').first():
        annee = AnneeUniversitaire(libelle='2025-2026', active=True)
        db.session.add(annee)

    db.session.commit()
    click.echo('✓ Données initiales insérées avec succès.')
