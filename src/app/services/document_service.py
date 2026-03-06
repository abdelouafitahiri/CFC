"""
Service Document — gestion des pièces jointes.
Document Service — attachment management.
"""

import os
import uuid
from datetime import datetime, timezone
from werkzeug.utils import secure_filename
from flask import current_app
from app.extensions import db
from app.models.document import Document


ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx'}


class DocumentService:
    """Service de gestion des documents."""

    @staticmethod
    def extension_autorisee(nom_fichier: str) -> bool:
        """Vérifie si l'extension du fichier est autorisée."""
        return '.' in nom_fichier and \
               nom_fichier.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

    @staticmethod
    def sauvegarder_document(fichier, inscription_id: int,
                             type_document: str = None) -> Document:
        """
        Sauvegarde un fichier uploadé et crée l'entrée en BDD.

        Args:
            fichier: Objet FileStorage (depuis le formulaire)
            inscription_id: ID de l'inscription liée
            type_document: Type du document (CV, Diplôme, etc.)

        Returns:
            Document créé
        """
        if not fichier or not fichier.filename:
            raise ValueError("Aucun fichier fourni.")

        nom_original = secure_filename(fichier.filename)
        if not DocumentService.extension_autorisee(nom_original):
            raise ValueError(f"Extension non autorisée. Extensions acceptées : {ALLOWED_EXTENSIONS}")

        # Générer un nom unique
        ext = nom_original.rsplit('.', 1)[1].lower()
        nom_fichier = f"{uuid.uuid4().hex}.{ext}"

        # Créer le sous-dossier par inscription
        dossier = os.path.join(current_app.config['UPLOAD_FOLDER'], str(inscription_id))
        os.makedirs(dossier, exist_ok=True)

        chemin = os.path.join(dossier, nom_fichier)
        fichier.save(chemin)

        # Créer l'entrée en BDD
        document = Document(
            nom_fichier=nom_fichier,
            nom_original=nom_original,
            type_document=type_document,
            chemin_fichier=chemin,
            taille=os.path.getsize(chemin),
            mime_type=fichier.content_type,
            inscription_id=inscription_id
        )

        db.session.add(document)
        db.session.commit()

        return document

    @staticmethod
    def supprimer_document(document_id: int):
        """Supprime un document (fichier + BDD)."""
        document = db.session.get(Document, document_id)
        if document:
            # Supprimer le fichier physique
            if os.path.exists(document.chemin_fichier):
                os.remove(document.chemin_fichier)
            db.session.delete(document)
            db.session.commit()

    @staticmethod
    def lister_par_inscription(inscription_id: int) -> list[Document]:
        """Liste les documents d'une inscription."""
        return Document.query.filter_by(inscription_id=inscription_id).all()
