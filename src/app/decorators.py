"""
Décorateurs de sécurité RBAC.
RBAC Security Decorators.

Contrôle d'accès basé sur les rôles pour les routes Flask.
"""

from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user, login_required
from app.models.enums import RoleType


def role_required(*role_types: RoleType):
    """
    Décorateur : vérifie que l'utilisateur connecté possède
    au moins un des rôles spécifiés.

    Usage :
        @role_required(RoleType.SUPER_ADMIN)
        @role_required(RoleType.ADMIN_ETABLISSEMENT, RoleType.SUPER_ADMIN)
    """
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            if not any(current_user.has_role(rt) for rt in role_types):
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def permission_required(permission_code: str):
    """
    Décorateur : vérifie que l'utilisateur connecté possède
    une permission spécifique (via ses rôles).

    Usage :
        @permission_required('FORMATION_CREER')
    """
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            if not current_user.has_permission(permission_code):
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def super_admin_required(f):
    """Raccourci : seul le Super Admin peut accéder."""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_super_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def admin_etablissement_required(f):
    """Raccourci : Admin d'établissement ou Super Admin."""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not (current_user.is_admin_etablissement or current_user.is_super_admin):
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def coordinateur_required(f):
    """Raccourci : Coordinateur ou rôles supérieurs."""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not (current_user.is_coordinateur or current_user.is_admin_etablissement
                or current_user.is_super_admin):
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def candidat_required(f):
    """Raccourci : seul un Candidat peut accéder."""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_candidat:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function
