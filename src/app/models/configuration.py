"""
Modèle Configuration — paramètres globaux du système.
Configuration Model — global system settings.
"""

from app.extensions import db


class Configuration(db.Model):
    """
    Représente un paramètre de configuration global.
    Represents a global configuration parameter.

    Géré par le Super Admin.
    """
    __tablename__ = 'configuration'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    cle = db.Column(db.String(100), unique=True, nullable=False, index=True)
    valeur = db.Column(db.Text, nullable=False)
    description = db.Column(db.String(255))

    def __repr__(self):
        return f'<Configuration {self.cle}={self.valeur}>'
