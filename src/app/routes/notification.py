"""
Routes Notification — gestion des notifications utilisateur.
Notification Routes — user notification management.
"""

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.services.notification_service import NotificationService

notification_bp = Blueprint('notification', __name__)


@notification_bp.route('/')
@login_required
def liste():
    """Liste des notifications de l'utilisateur."""
    notifications = NotificationService.lister_notifications(current_user.id)
    return render_template('notifications/liste.html', notifications=notifications)


@notification_bp.route('/<int:notification_id>/lire', methods=['POST'])
@login_required
def marquer_lue(notification_id):
    """Marque une notification comme lue."""
    NotificationService.marquer_lue(notification_id)
    return redirect(url_for('notification.liste'))


@notification_bp.route('/tout-lire', methods=['POST'])
@login_required
def tout_marquer_lues():
    """Marque toutes les notifications comme lues."""
    notifications = NotificationService.lister_notifications(
        current_user.id, non_lues_seulement=True
    )
    for n in notifications:
        NotificationService.marquer_lue(n.id)
    flash('Toutes les notifications ont été marquées comme lues.', 'info')
    return redirect(url_for('notification.liste'))
