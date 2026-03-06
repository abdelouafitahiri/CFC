"""
Modèle Inscription — représente la candidature d'un étudiant.
Inscription Model — represents a student's application.

Cycle de vie :
    PRE_INSCRIPTION → DOSSIER_SOUMIS → EN_COURS_VALIDATION → ACCEPTEE → INSCRIT
                                                            → REFUSEE
"""

from datetime import datetime, timezone
from app.extensions import db
from app.models.enums import EtatInscription


class Inscription(db.Model):
    """
    Inscription d'un candidat à une formation.
    Candidate registration to a training program.
    """
    __tablename__ = 'inscription'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    etat = db.Column(db.Enum(EtatInscription), default=EtatInscription.PRE_INSCRIPTION,
                     nullable=False)
    date_preinscription = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    date_soumission = db.Column(db.DateTime, nullable=True)
    date_decision = db.Column(db.DateTime, nullable=True)
    date_inscription_finale = db.Column(db.DateTime, nullable=True)
    motif_refus = db.Column(db.Text, nullable=True)
    commentaire = db.Column(db.Text, nullable=True)

    # ── Relations ──

    # Candidat
    candidat_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'), nullable=False)

    # Formation
    formation_id = db.Column(db.Integer, db.ForeignKey('formation.id'), nullable=False)

    # Documents joints (composition 1:N)
    documents = db.relationship('Document', backref='inscription', lazy='dynamic',
                                cascade='all, delete-orphan')

    # ── Contrainte d'unicité : un candidat ne peut s'inscrire qu'une fois par formation ──
    __table_args__ = (
        db.UniqueConstraint('candidat_id', 'formation_id', name='uq_candidat_formation'),
    )

    # ── Méthodes métier ──

    def soumettre_dossier(self):
        """Soumet le dossier (passe de PRE_INSCRIPTION à DOSSIER_SOUMIS)."""
        if self.etat != EtatInscription.PRE_INSCRIPTION:
            raise ValueError("Le dossier ne peut être soumis que depuis l'état PRE_INSCRIPTION.")
        if self.documents.count() == 0:
            raise ValueError("Au moins un document doit être joint au dossier.")
        self.etat = EtatInscription.DOSSIER_SOUMIS
        self.date_soumission = datetime.now(timezone.utc)

    def passer_en_validation(self):
        """Passe le dossier en cours de validation."""
        if self.etat != EtatInscription.DOSSIER_SOUMIS:
            raise ValueError("Le dossier doit être soumis pour être mis en validation.")
        self.etat = EtatInscription.EN_COURS_VALIDATION

    def accepter(self, commentaire: str = None):
        """Accepte l'inscription."""
        if self.etat != EtatInscription.EN_COURS_VALIDATION:
            raise ValueError("L'inscription doit être en cours de validation pour être acceptée.")
        self.etat = EtatInscription.ACCEPTEE
        self.date_decision = datetime.now(timezone.utc)
        if commentaire:
            self.commentaire = commentaire

    def refuser(self, motif: str):
        """Refuse l'inscription."""
        if self.etat not in (EtatInscription.EN_COURS_VALIDATION, EtatInscription.PRE_INSCRIPTION):
            raise ValueError("L'inscription ne peut pas être refusée depuis son état actuel.")
        self.etat = EtatInscription.REFUSEE
        self.date_decision = datetime.now(timezone.utc)
        self.motif_refus = motif

    def confirmer_inscription(self):
        """Confirme l'inscription finale (ACCEPTEE → INSCRIT)."""
        if self.etat != EtatInscription.ACCEPTEE:
            raise ValueError("L'inscription doit être acceptée pour être confirmée.")
        self.etat = EtatInscription.INSCRIT
        self.date_inscription_finale = datetime.now(timezone.utc)

    def __repr__(self):
        return f'<Inscription {self.candidat_id} → {self.formation_id} [{self.etat.value}]>'
