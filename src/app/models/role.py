"""
Modèle Role — modèle RBAC.
Role Model — RBAC model.
"""

from app.extensions import db
from app.models.enums import RoleType

# Table d'association Role ↔ Permission (Many-to-Many)
role_permission = db.Table(
    'role_permission',
    db.Column('role_id', db.Integer, db.ForeignKey('role.id'), primary_key=True),
    db.Column('permission_id', db.Integer, db.ForeignKey('permission.id'), primary_key=True)
)


class Role(db.Model):
    """
    Représente un rôle dans le système RBAC.
    Represents a role in the RBAC system.

    Rôles : SUPER_ADMIN, ADMIN_ETABLISSEMENT, COORDINATEUR, CANDIDAT
    """
    __tablename__ = 'role'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    type = db.Column(db.Enum(RoleType), unique=True, nullable=False)
    description = db.Column(db.String(255))

    # Relations
    permissions = db.relationship(
        'Permission',
        secondary=role_permission,
        lazy='joined',
        backref=db.backref('roles', lazy='dynamic')
    )

    def __repr__(self):
        return f'<Role {self.type.value}>'

    def __str__(self):
        return self.type.value

    def has_permission(self, code: str) -> bool:
        """Vérifie si le rôle possède une permission donnée."""
        return any(p.code == code for p in self.permissions)
