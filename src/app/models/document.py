"""
Modèle Document — pièce jointe au dossier d'inscription.
Document Model — attachment to the registration file.
"""

from datetime import datetime, timezone
from app.extensions import db


class Document(db.Model):
    """
    Représente un document joint au dossier de candidature.
    Represents a document attached to the application file.
    """
    __tablename__ = 'document'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nom_fichier = db.Column(db.String(255), nullable=False)
    nom_original = db.Column(db.String(255), nullable=False)
    type_document = db.Column(db.String(100))     # ex : CV, Diplôme, Relevé de notes
    chemin_fichier = db.Column(db.String(500), nullable=False)
    taille = db.Column(db.Integer)                # en octets
    mime_type = db.Column(db.String(100))
    date_upload = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Inscription liée
    inscription_id = db.Column(db.Integer, db.ForeignKey('inscription.id'), nullable=False)

    def __repr__(self):
        return f'<Document {self.nom_original}>'

    def __str__(self):
        return self.nom_original
