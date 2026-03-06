"""
Modèle Formation — représente un programme de formation continue.
Formation Model — represents a continuing education program.
"""

from datetime import datetime, timezone
from app.extensions import db
from app.models.enums import EtatFormation

# Table d'association Formation ↔ Coordinateur (Many-to-Many)
formation_coordinateur = db.Table(
    'formation_coordinateur',
    db.Column('formation_id', db.Integer, db.ForeignKey('formation.id'), primary_key=True),
    db.Column('utilisateur_id', db.Integer, db.ForeignKey('utilisateur.id'), primary_key=True)
)


class Formation(db.Model):
    """
    Représente une formation continue.
    Represents a continuing education program.

    Cycle de vie : BROUILLON → PUBLIEE → ARCHIVEE
    """
    __tablename__ = 'formation'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    intitule = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text)
    objectifs = db.Column(db.Text)
    conditions_admission = db.Column(db.Text)
    duree = db.Column(db.String(100))          # ex : "6 mois", "1 an"
    frais_inscription = db.Column(db.Float, default=0.0)
    nombre_places = db.Column(db.Integer)
    etat = db.Column(db.Enum(EtatFormation), default=EtatFormation.BROUILLON, nullable=False)
    date_creation = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    date_modification = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                                  onupdate=lambda: datetime.now(timezone.utc))

    # ── Relations ──

    # Établissement parent
    etablissement_id = db.Column(db.Integer, db.ForeignKey('etablissement.id'), nullable=False)

    # Année universitaire
    annee_universitaire_id = db.Column(db.Integer, db.ForeignKey('annee_universitaire.id'),
                                       nullable=True)
    annee_universitaire = db.relationship('AnneeUniversitaire', backref='formations')

    # Coordinateurs (Many-to-Many)
    coordinateurs = db.relationship(
        'Utilisateur',
        secondary=formation_coordinateur,
        lazy='joined',
        backref=db.backref('formations_coordonnees', lazy='dynamic')
    )

    # Période d'inscription (1:0..1)
    periode_inscription = db.relationship(
        'PeriodeInscription',
        backref='formation',
        uselist=False,
        cascade='all, delete-orphan'
    )

    # Inscriptions (1:N)
    inscriptions = db.relationship(
        'Inscription',
        backref='formation',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    # ── Propriétés ──

    @property
    def est_publiee(self) -> bool:
        """Vérifie si la formation est publiée."""
        return self.etat == EtatFormation.PUBLIEE

    @property
    def inscriptions_ouvertes(self) -> bool:
        """
        Vérifie si les inscriptions sont ouvertes.
        Conditions : formation publiée ET période d'inscription active.
        """
        if not self.est_publiee or not self.periode_inscription:
            return False
        return self.periode_inscription.est_ouverte

    @property
    def nombre_inscrits(self) -> int:
        """Retourne le nombre d'inscriptions actives (non refusées)."""
        from app.models.enums import EtatInscription
        return self.inscriptions.filter(
            Inscription.etat.notin_([EtatInscription.REFUSEE])
        ).count()

    @property
    def places_restantes(self) -> int | None:
        """Retourne le nombre de places restantes, ou None si illimité."""
        if self.nombre_places is None:
            return None
        return max(0, self.nombre_places - self.nombre_inscrits)

    # ── Méthodes métier ──

    def peut_publier(self) -> bool:
        """Vérifie si la formation peut être publiée."""
        return self.etat == EtatFormation.BROUILLON

    def peut_archiver(self) -> bool:
        """Vérifie si la formation peut être archivée."""
        return self.etat == EtatFormation.PUBLIEE

    def peut_remettre_brouillon(self) -> bool:
        """Vérifie si la formation peut revenir en brouillon (aucune inscription en cours)."""
        from app.models.enums import EtatInscription
        if self.etat != EtatFormation.PUBLIEE:
            return False
        return self.inscriptions.filter(
            Inscription.etat.notin_([EtatInscription.REFUSEE])
        ).count() == 0

    def publier(self):
        """Publie la formation."""
        if not self.peut_publier():
            raise ValueError("La formation ne peut pas être publiée depuis son état actuel.")
        self.etat = EtatFormation.PUBLIEE

    def archiver(self):
        """Archive la formation."""
        if not self.peut_archiver():
            raise ValueError("La formation ne peut pas être archivée depuis son état actuel.")
        self.etat = EtatFormation.ARCHIVEE

    def remettre_brouillon(self):
        """Remet la formation en brouillon."""
        if not self.peut_remettre_brouillon():
            raise ValueError("La formation ne peut pas être remise en brouillon.")
        self.etat = EtatFormation.BROUILLON

    def __repr__(self):
        return f'<Formation {self.intitule[:50]}>'

    def __str__(self):
        return self.intitule
