"""
Modèle Etablissement — représente une faculté ou école.
Etablissement Model — represents a faculty or school.
"""

from app.extensions import db


class Etablissement(db.Model):
    """
    Représente un établissement de l'université (Faculté / École).
    Represents a university institution (Faculty / School).
    """
    __tablename__ = 'etablissement'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nom = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    adresse = db.Column(db.String(300))
    telephone = db.Column(db.String(20))
    email = db.Column(db.String(150))
    site_web = db.Column(db.String(200))
    actif = db.Column(db.Boolean, default=True, nullable=False)

    # ── Relations ──

    # Formations de l'établissement (composition 1:N)
    formations = db.relationship('Formation', backref='etablissement', lazy='dynamic',
                                 cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Etablissement {self.code}>'

    def __str__(self):
        return self.nom
