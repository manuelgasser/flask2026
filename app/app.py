import os
from flask import Flask, abort, flash, jsonify, render_template, request, redirect, session, url_for
from services import math_service, auth_service
from config import DevelopmentConfig, ProductionConfig
import db
from repository import postgresql_repo as db_repo

# Definieren einer Variable, die die aktuelle Datei zum Zentrum der Anwendung macht.
app = Flask(__name__)

"""
Festlegen einer Route für die Homepage. Der String in den Klammern
bildet das URL-Muster ab, unter dem der folgende Code ausgeführt
werden soll.
z.B.
* @app.route('/')    -> http://127.0.0.1:5000/
* @app.route('/home') -> http://127.0.0.1:5000/home
"""

### Vorbereitungen ###
#-------------------------------
# Hier wird die Konfiguration der App festgelegt. In DevelopmentConfig werden z.B. Debugging-Informationen angezeigt, in ProductionConfig nicht.
# Hier musst du nichts ändern.
#-------------------------------
# Render setzt automatisch die Umgebungsvariable RENDER=true. Dort läuft die Produktion,
# überall sonst (lokal, auch bei 'flask'-Befehlen wie 'flask run') die Entwicklungs-Konfiguration.
if os.environ.get('RENDER'):
    app.config.from_object(ProductionConfig)
else:
    app.config.from_object(DevelopmentConfig)

if not app.config.get('SECRET_KEY'):
    raise RuntimeError("Set the SECRET_KEY environment variable before starting the app.")

# Datenbank: schliesst die Verbindung nach jedem Request und registriert den Befehl 'flask init-db'
db.init_app(app)

# mock data
languages = [
    {"name": "Python", "creator": "Guido van Rossum", "year": 1991},
    {"name": "JavaScript", "creator": "Brendan Eich", "year": 1995},
    {"name": "Java", "creator": "James Gosling", "year": 1995},
    {"name": "C#", "creator": "Microsoft", "year": 2000},
    {"name": "Ruby", "creator": "Yukihiro Matsumoto", "year": 1995},
]

### Routes: Hier werden die URLs definiert, die aufgerufen werden können. ###

#-------------------------------
# GET Request 
# Daten werden nicht übergeben, sondern nur die HTML-Datei.
# Wenn nicht anderst angegeben, ist GET die Standardmethode.
# Ansonsten muss man explizit angeben, welche Methoden erlaubt sind, z.B. @app.route("/submit", methods=["POST"])
#* @app.route('/')    -> http://127.0.0.1:5000/
#* @app.route('/home') -> http://127.0.0.1:5000/home
#-------------------------------
@app.route('/')
def home():
    print(math_service.add(1.0, 2.0))
    app.logger.info("Rendering home page")
    # Produkte aus der Datenbank laden
    products = db_repo.get_all_products()
    # render_template() rendert die HTML-Datei und gibt sie als String zurück.
    # rendern bedeutet, dass Platzhalter in der HTML-Datei durch die übergebenen Daten ersetzt werden.
    return render_template("home.html", products=products)

#-------------------------------
# GET Request 
# URL-Parameter: <name> ist ein Teil des Pfads, z.B. /url-params/Erijon
# Wenn kein Name angegeben wird, wird der Default-Wert "Guest" verwendet.
#-------------------------------
@app.route('/url-params/', defaults={'name': 'Guest'})
@app.route('/url-params/<name>')
def url_params(name) -> str:
    app.logger.info(f"Greeting {name}")
    # Hier wird der Name als Variable an die HTML-Datei übergeben, die ihn dann anzeigen kann.
    return render_template("url_params.html", name=name)

#-------------------------------
# GET Request 
# Query-Parameter: alles nach dem "?" in der URL, z.B. /query-params?sort=year
#-------------------------------
@app.route("/query-params")
def query_params() -> str:
    # request.args.get() liefert den Wert des Query-Parameters "sort" zurück, oder None, wenn nichts vorhanden ist.
    sort = request.args.get("sort")
    if sort is None:
        sorted_languages = languages
    # Hier wird geprüft, ob der Parameter sort in der Liste der erlaubten Werte ist. Wenn nicht, wird ein 400 Fehler ausgelöst.
    elif sort in ("name", "creator", "year"):
        sorted_languages = sorted(languages, key=lambda language: language[sort])
    else:
        # abort() bricht die Anfrage sofort mit einem HTTP-Fehlercode ab.
        # Der passende @app.errorhandler (siehe unten) erzeugt die Fehlerseite.
        abort(400, description=f"Unbekannter Sortierparameter: '{sort}'. Erlaubt sind name, creator und year.")
    return render_template("query_params.html", languages=sorted_languages, sort=sort)

#-------------------------------
# POST Request 
# Daten werden vom Browser an den Server gesendet, hier über ein Formular.
#-------------------------------
@app.route("/submit", methods=["POST"])
def submit():
    app.logger.info("Form submitted")
    # Die Formulardaten stehen in request.form (Schlüssel = name-Attribut des <input>).
    # strip() entfernt Leerzeichen am Anfang und Ende des Strings.
    name = request.form.get("name", "").strip()

    # flash() legt eine Nachricht in der Session (Cookies) ab.
    # Die Nachricht wird auf der nächsten Seite einmalig angezeigt
    if not name:
        flash("Bitte gib einen Namen ein.", "error")
        return redirect(url_for("home"))
    flash(f"Danke, {name}! Formular erfolgreich gesendet.", "success")
    return redirect(url_for("url_params", name=name))

#-------------------------------
# GET und POST Requests in einer Route:
#-------------------------------
@app.route("/get-post", methods=["GET", "POST"])
def get_post():
    # Dieselbe URL, zwei verschiedene Fälle – request.method sagt uns, welcher es ist.
    if request.method == "POST":
        # Fall 1: Das Formular wurde abgeschickt.
        # Die Formulardaten stehen in request.form (Schlüssel = name-Attribut des <input>).
        message = request.form.get("message", "")
        message = message.strip()  # Leerzeichen am Anfang/Ende entfernen
    else:
        # Fall 2: Die Seite wurde normal aufgerufen (GET), z.B. über einen Link.
        # Es wurde noch nichts gesendet, also gibt es auch keine Nachricht.
        message = None

    return render_template("get_post.html", method=request.method, message=message)
 


### Datenbank Routen ###

#-------------------------------
# Produkt hinzufügen (POST) und in der Datenbank speichern
#-------------------------------
@app.route('/add-product', methods=['POST'])
def add_product():
    name = request.form['name']
    price = request.form['price']
    if db_repo.add_product(name, price):
        flash('Produkt hinzugefügt!', 'success')
    else:
        flash(f'Ein Produkt mit dem Namen "{name}" existiert bereits.', 'error')
    return redirect(url_for('home'))

#-------------------------------
# Login / Registrierung mit Benutzern aus der Datenbank
#-------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        action = request.form['action']
        username = request.form['username']
        password = request.form['password']

        if action == 'register':
            if db_repo.create_user(username, password):
                flash('Registriert! Jetzt einloggen.', 'success')
            else:
                flash('Username vergeben.', 'error')

        elif action == 'login':
            user_id = auth_service.authenticate(username, password)
            if user_id:
                session['user_id'] = user_id
                return redirect(url_for('profile'))
            else:
                flash('Falsche Daten.', 'error')

    return render_template('login.html')

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = db_repo.get_user_by_id(session['user_id'])
    return render_template('profile.html', username=user[1], user_id=user[0])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))



### Erweiterte Route Beispiele ###

#-------------------------------
# Session-Zähler: Zählt, wie oft der Benutzer die Seite besucht hat.
# In Sessions können Daten gespeichert werden, die zwischen verschiedenen Requests erhalten bleiben.
#-------------------------------
@app.route("/session-counter")
def session_counter():
    # session ist ein Dictionary, das automatisch in Cookies gespeichert wird.
    # Hier wird der Zähler aus der Session gelesen, um 1 erhöht und wieder gespeichert.
    # Wenn der Zähler noch nicht existiert, wird er auf 0 gesetzt.
    count = session.get("counter", 0) + 1
    session["counter"] = count
    return render_template("session_counter.html", count=count)

#-------------------------------
# JSON-API: Liefert dieselben Daten wie /query-params, aber als JSON für Programme (z.B. JavaScript mit fetch()) statt als HTML für Menschen.
#-------------------------------
@app.route("/api/languages")
def api_languages():
    # jsonify() wandelt ein Python-Objekt (z.B. Liste oder Dictionary) in JSON um und setzt den Content-Type vom Response auf application/json.
    return jsonify(languages)



### Error Handling: Eigene Fehlerseiten statt der Standardseite von Flask. ###

#-------------------------------
# Eigene Fehlerseiten: Statt der Standardseite von Flask wird error.html angezeigt.
# 404 tritt z.B. bei einer unbekannten URL auf, 400 durch abort(400).
#-------------------------------
@app.errorhandler(400)
@app.errorhandler(404)
def handle_error(error):
    # Wichtig: den Statuscode als zweiten Wert mitgeben, sonst wäre es 200 (OK).
    return render_template("error.html", code=error.code, message=error.description), error.code


# Hier wird die App gestartet, wenn die Datei direkt ausgeführt wird.
if __name__ == '__main__':
    app.run(port=5000)