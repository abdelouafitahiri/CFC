"""
Modèle Utilisateur — représente tout acteur du système.
User Model — represents any system actor.

Un utilisateur peut avoir un ou plusieurs rôles (RBAC).
A user can have one or more roles (RBAC).
"""

from datetime import datetime, timezone
from flask_login import UserMixin
from app.extensions import db, bcrypt
from app.models.enums import RoleType

# Table d'association Utilisateur ↔ Role (Many-to-Many)
utilisateur_role = db.Table(
    'utilisateur_role',
    db.Column('utilisateur_id', db.Integer, db.ForeignKey('utilisateur.id'), primary_key=True),
    db.Column('role_id', db.Integer, db.ForeignKey('role.id'), primary_key=True)
)


class Utilisateur(UserMixin, db.Model):
    """
    Entité Utilisateur — représente tout acteur du système.
    User entity — represents any system actor.
    """
    __tablename__ = 'utilisateur'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    mot_de_passe_hash = db.Column(db.String(255), nullable=False)
    telephone = db.Column(db.String(20))
    date_creation = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    actif = db.Column(db.Boolean, default=True, nullable=False)

    # ── Relations ──

    # Rôles de l'utilisateur (Many-to-Many)
    roles = db.relationship(
        'Role',
        secondary=utilisateur_role,
        lazy='joined',
        backref=db.backref('utilisateurs', lazy='dynamic')
    )

    # Établissement administré (pour ADMIN_ETABLISSEMENT)
    etablissement_id = db.Column(db.Integer, db.ForeignKey('etablissement.id'), nullable=True)
    etablissement = db.relationship('Etablissement', backref='admins', foreign_keys=[etablissement_id])

    # Inscriptions soumises (pour CANDIDAT)
    inscriptions = db.relationship('Inscription', backref='candidat', lazy='dynamic')

    # Notifications reçues
    notifications = db.relationship('Notification', backref='destinataire', lazy='dynamic')

    # ── Propriétés ──

    @property
    def nom_complet(self) -> str:
        """Retourne le nom complet (prénom + nom)."""
        return f'{self.prenom} {self.nom}'

    @property
    def mot_de_passe(self):
        raise AttributeError('Le mot de passe n\'est pas lisible directement.')

    @mot_de_passe.setter
    def mot_de_passe(self, password: str):
        """Hash le mot de passe avant stockage."""
        self.mot_de_passe_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    # ── Méthodes ──

    def verifier_mot_de_passe(self, password: str) -> bool:
        """Vérifie le mot de passe contre le hash stocké."""
        return bcrypt.check_password_hash(self.mot_de_passe_hash, password)

    def has_role(self, role_type: RoleType) -> bool:
        """Vérifie si l'utilisateur possède un rôle donné."""
        return any(r.type == role_type for r in self.roles)

    def has_permission(self, code: str) -> bool:
        """Vérifie si l'utilisateur possède une permission (via ses rôles)."""
        return any(r.has_permission(code) for r in self.roles)

    @property
    def is_super_admin(self) -> bool:
        return self.has_role(RoleType.SUPER_ADMIN)

    @property
    def is_admin_etablissement(self) -> bool:
        return self.has_role(RoleType.ADMIN_ETABLISSEMENT)

    @property
    def is_coordinateur(self) -> bool:
        return self.has_role(RoleType.COORDINATEUR)

    @property
    def is_candidat(self) -> bool:
        return self.has_role(RoleType.CANDIDAT)

    def __repr__(self):
        return f'<Utilisateur {self.email}>'

    def __str__(self):
        return self.nom_complet
