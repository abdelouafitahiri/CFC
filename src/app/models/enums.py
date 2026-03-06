"""
Enums du domaine métier CFC.
CFC Business Domain Enumerations.
"""

import enum


class RoleType(enum.Enum):
    """
    Types de rôles dans le système RBAC.
    Role types in the RBAC system.
    """
    SUPER_ADMIN = 'SUPER_ADMIN'
    ADMIN_ETABLISSEMENT = 'ADMIN_ETABLISSEMENT'
    COORDINATEUR = 'COORDINATEUR'
    CANDIDAT = 'CANDIDAT'


class EtatFormation(enum.Enum):
    """
    États du cycle de vie d'une formation.
    Training program lifecycle states.

    Transitions :
        BROUILLON → PUBLIEE → ARCHIVEE
        PUBLIEE → BROUILLON (si aucune inscription en cours)
        ARCHIVEE → PUBLIEE (cas exceptionnel, réactivation)
    """
    BROUILLON = 'BROUILLON'
    PUBLIEE = 'PUBLIEE'
    ARCHIVEE = 'ARCHIVEE'


class EtatInscription(enum.Enum):
    """
    États du cycle de vie d'une inscription.
    Registration lifecycle states.

    Transitions :
        PRE_INSCRIPTION → DOSSIER_SOUMIS → EN_COURS_VALIDATION → ACCEPTEE → INSCRIT
                                                                → REFUSEE
        PRE_INSCRIPTION → REFUSEE (fermeture automatique, dossier non soumis)
    """
    PRE_INSCRIPTION = 'PRE_INSCRIPTION'
    DOSSIER_SOUMIS = 'DOSSIER_SOUMIS'
    EN_COURS_VALIDATION = 'EN_COURS_VALIDATION'
    ACCEPTEE = 'ACCEPTEE'
    REFUSEE = 'REFUSEE'
    INSCRIT = 'INSCRIT'


class TypeNotification(enum.Enum):
    """
    Types de notifications.
    Notification types.
    """
    OUVERTURE_INSCRIPTIONS = 'OUVERTURE_INSCRIPTIONS'
    FERMETURE_INSCRIPTIONS = 'FERMETURE_INSCRIPTIONS'
    DOSSIER_DEPOSE = 'DOSSIER_DEPOSE'
    INSCRIPTION_ACCEPTEE = 'INSCRIPTION_ACCEPTEE'
    INSCRIPTION_REFUSEE = 'INSCRIPTION_REFUSEE'
    RAPPEL = 'RAPPEL'
