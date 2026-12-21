import click
import psycopg2
import psycopg2.extras
from flask import current_app, g

def get_db():
    if 'db' not in g:
        # holt url aus der Config (die sie aus .env hat)
        db_url = current_app.config.get('DB_URL')
        if not db_url:
            # Ohne URL würde psycopg2 still localhost:5432 versuchen und eine verwirrende Fehlermeldung liefern.
            raise RuntimeError("DATABASE_URL ist nicht gesetzt. Lokal in app/.env eintragen, auf Render als Environment Variable.")
        g.db = psycopg2.connect(db_url)
        g.db.cursor_factory = psycopg2.extras.DictCursor
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

@click.command('init-db')
def init_db_command():
    """Clear the existing data and create new tables."""
    init_db()
    click.echo('Initialized the database.')

def init_db():
    db = get_db()
    #Liest schema.sql
    with current_app.open_resource('schema.sql') as f:
        content = f.read().decode('utf8')
        with db.cursor() as cursor:
            cursor.execute(content)
        db.commit()

def init_app(app):
    # Schliesse die DB nach jedem Request
    app.teardown_appcontext(close_db)
    #Fügt den Befehl 'flask init-db' hinzu
    app.cli.add_command(init_db_command)