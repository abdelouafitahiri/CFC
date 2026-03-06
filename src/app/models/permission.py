"""
Modèle Permission — granularité fine du contrôle d'accès.
Permission Model — fine-grained access control.
"""

from app.extensions import db


class Permission(db.Model):
    """
    Représente une permission unitaire dans le système RBAC.
    Represents a single permission in the RBAC system.

    Exemples : FORMATION_CREER, INSCRIPTION_VALIDER, ETABLISSEMENT_GERER, ...
    """
    __tablename__ = 'permission'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    code = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.String(255))

    def __repr__(self):
        return f'<Permission {self.code}>'

    def __str__(self):
        return self.code
