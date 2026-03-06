"""
Modèle PeriodeInscription — période d'ouverture des inscriptions.
PeriodeInscription Model — registration opening period.
"""

from datetime import datetime, timezone
from app.extensions import db


class PeriodeInscription(db.Model):
    """
    Représente la période d'inscription d'une formation.
    Represents the registration period of a training program.

    Gérée par le Coordinateur : ouverture et fermeture des inscriptions.
    """
    __tablename__ = 'periode_inscription'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # Dates de la période
    date_ouverture = db.Column(db.DateTime, nullable=False)
    date_fermeture = db.Column(db.DateTime, nullable=False)

    # État explicite
    inscriptions_ouvertes = db.Column(db.Boolean, default=False, nullable=False)

    # Formation liée (1:1)
    formation_id = db.Column(db.Integer, db.ForeignKey('formation.id'),
                             unique=True, nullable=False)

    # ── Propriétés ──

    @property
    def est_ouverte(self) -> bool:
        """
        Vérifie si la période est actuellement ouverte.
        Conditions : flag activé ET date courante dans l'intervalle.
        """
        if not self.inscriptions_ouvertes:
            return False
        maintenant = datetime.now(timezone.utc)
        return self.date_ouverture <= maintenant <= self.date_fermeture

    @property
    def est_expiree(self) -> bool:
        """Vérifie si la date de fermeture est dépassée."""
        return datetime.now(timezone.utc) > self.date_fermeture

    # ── Méthodes métier ──

    def ouvrir(self):
        """Active l'ouverture des inscriptions."""
        self.inscriptions_ouvertes = True

    def fermer(self):
        """Ferme les inscriptions."""
        self.inscriptions_ouvertes = False

    def __repr__(self):
        return f'<PeriodeInscription {self.date_ouverture} - {self.date_fermeture}>'
