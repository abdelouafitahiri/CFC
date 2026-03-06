"""
Modèle AnneeUniversitaire — année académique en cours.
AnneeUniversitaire Model — current academic year.
"""

from app.extensions import db


class AnneeUniversitaire(db.Model):
    """
    Représente une année universitaire (ex : 2025-2026).
    Represents an academic year (e.g., 2025-2026).
    """
    __tablename__ = 'annee_universitaire'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    libelle = db.Column(db.String(20), unique=True, nullable=False)   # ex : "2025-2026"
    active = db.Column(db.Boolean, default=False)
    date_debut = db.Column(db.Date, nullable=True)
    date_fin = db.Column(db.Date, nullable=True)

    def __repr__(self):
        return f'<AnneeUniversitaire {self.libelle}>'

    def __str__(self):
        return self.libelle
