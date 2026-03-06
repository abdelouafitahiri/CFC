"""
Modèle Notification — notifications système et email.
Notification Model — system and email notifications.
"""

from datetime import datetime, timezone
from app.extensions import db
from app.models.enums import TypeNotification


class Notification(db.Model):
    """
    Représente une notification envoyée à un utilisateur.
    Represents a notification sent to a user.
    """
    __tablename__ = 'notification'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    type = db.Column(db.Enum(TypeNotification), nullable=False)
    titre = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    lue = db.Column(db.Boolean, default=False)
    date_creation = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    date_lecture = db.Column(db.DateTime, nullable=True)

    # Destinataire
    destinataire_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'), nullable=False)

    # ── Méthodes ──

    def marquer_lue(self):
        """Marque la notification comme lue."""
        self.lue = True
        self.date_lecture = datetime.now(timezone.utc)

    def __repr__(self):
        return f'<Notification {self.type.value} → {self.destinataire_id}>'
