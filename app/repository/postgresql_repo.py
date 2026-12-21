from psycopg2 import errors
from db import get_db

# Hinweis zu "with conn.cursor() as cur":
# Der Cursor wird am Ende des with-Blocks automatisch geschlossen –
# auch dann, wenn dazwischen ein Fehler auftritt. Ein manuelles cur.close() ist nicht nötig.

def add_product(name, price):
    """Speichert ein Produkt. Gibt False zurück, wenn der Name schon existiert."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO product (name, price) VALUES (%s, %s)",
                (name, price)
            )
        conn.commit()
        return True
    except errors.UniqueViolation:
        # Nur den erwarteten Fehler (Name doppelt) abfangen.
        # Andere Fehler (z.B. DB nicht erreichbar) werden bewusst nicht versteckt.
        conn.rollback()
        return False

def get_all_products():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, price FROM product")
        return cur.fetchall()


def create_user(username, password):
    """Legt einen User an. Gibt die neue ID zurück oder None, wenn der Username vergeben ist."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s) RETURNING id",
                (username, password)
            )
            user_id = cur.fetchone()[0]
        conn.commit()
        return user_id
    except errors.UniqueViolation:
        conn.rollback()
        return None

def get_user_by_username(username):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT id, username, password FROM users WHERE username = %s", (username,))
        return cur.fetchone()

def get_user_by_id(user_id):
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT id, username FROM users WHERE id = %s", (user_id,))
        return cur.fetchone()
