"""
Point d'entrée de l'application.
Application entry point.

Usage :
    flask run                # Lancer en mode développement
    flask init-db            # Créer les tables
    flask seed               # Insérer les données initiales
"""

from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
