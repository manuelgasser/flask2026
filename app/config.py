import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

class Config:
    SESSION_COOKIE_NAME = 'simple_session'
    # Verbindungs-URL zur PostgreSQL-Datenbank (lokal aus app/.env, auf Render als Environment Variable)
    DB_URL = os.environ.get('DATABASE_URL')

class DevelopmentConfig(Config):
    DEBUG = True
    # Lokal: SECRET_KEY aus app/.env, falls vorhanden. Sonst greift der Ersatzwert.
    # Der Ersatzwert muss nicht angepasst werden – er wird nur beim lokalen Entwickeln genutzt.
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-not-secret')

class ProductionConfig(Config):
    DEBUG = False
    # Auf dem Server gibt es bewusst keinen Ersatzwert: SECRET_KEY muss dort als
    # Umgebungsvariable gesetzt sein, sonst startet die App nicht (siehe app.py).
    SECRET_KEY = os.environ.get('SECRET_KEY')