# flask template 🌶️

Dieses Projekt dient als Einstiegspunkt für die Entwicklung einer [flask](https://flask.palletsprojects.com/en/) Applikation.\
Das README erklärt auch gewisse Python-Basics 🐍\

## Was ist flask

Flask ist ein in Python geschriebenes Webframework.
Sein Fokus liegt auf Erweiterbarkeit und guter Dokumentation.
©️ Wikipedia

## Vorbereitungen

Installiere folgende Programme:

* **Python 3.15 oder neuer** → https://www.python.org/downloads/
* **VSCode** → https://code.visualstudio.com/download
  * In VSCode die Erweiterung **Python** (von Microsoft) installieren.

## Projekt holen

```command
git clone <<<REPO URL>>>
```

Alle folgenden Befehle werden in diesem Projektordner ausgeführt.

## venv (Virtual Environment)

### Was ist eine virtuelle Umgebung?

Eine venv ist für vieles zuständig.
Momentan ist es vereinfacht gesagt wie maven.
Es wird dazu genutzt, um Bibliotheken (z.B. flask) zu installieren für ein spezifisches Projekt.

### 1. Virtuelle Umgebung erstellen

Nur einmal nötig:

```command
py -m venv .venv
```

### 2. Virtuelle Umgebung aktivieren

Bei jedem neuen Terminal nötig:

```command
.\.venv\Scripts\activate
```

Deaktivieren geht bei laufender VENV mit:

```command
deactivate
```

Die venv ist aktiv, wenn vor der Eingabezeile `(.venv)` steht.

> ⚠️ **Fehler „Die Ausführung von Skripts ist auf diesem System deaktiviert“?**\
> PowerShell blockiert das Aktivierungsskript. Einmalig ausführen, danach funktioniert es:
>
> ```command
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

### 3. Abhängigkeiten installieren

Die benötigten Bibliotheken stehen im `requirements.txt` (im Prinzip ähnlich wie das `pom.xml` in einem Maven-Projekt).
Installieren **(venv zuerst aktivieren!)**:

```command
pip install -r requirements.txt
```

### 4. VSCode mit der venv verbinden

**Strg + Shift + P** → „Python: Select Interpreter“ → den Eintrag mit `.venv` wählen.\
Danach kennt VSCode die installierten Bibliotheken (Autovervollständigung, Debugging).


## Web Applikation starten

Mit aktivierter venv im Projektordner:

```command
python .\app\app.py
```

Danach im Browser öffnen: **http://127.0.0.1:5000**\
Beenden mit **Strg + C** im Terminal.

Beim direkten Start wird automatisch die Entwicklungskonfiguration verwendet (Debug-Modus mit Auto-Reload bei Code-Änderungen).

## Neue Abhängigkeiten hinzufügen

Erst später nötig. Neue Bibliothek installieren und in `requirements.txt` speichern:

```command
pip install <paketname>
pip freeze | Out-File -Encoding utf8 requirements.txt
```

## Ablauf HTTP Request / Response

Jede Seite, die du im Browser öffnest, folgt demselben Ablauf: Der Browser schickt eine **Anfrage (Request)**, Flask führt die passende Funktion aus und schickt eine **Antwort (Response)** zurück.

```mermaid
sequenceDiagram
    autonumber
    participant B as 🌐 Browser (Frontend)
    participant F as 🌶️ Flask (Backend)
    participant D as 🗄️ Daten / Datenbank

    B->>F: HTTP Request (z.B. GET /query-params?sort=year)
    F->>F: Passende Route suchen (@app.route)
    F->>F: Logik ausführen (prüfen, rechnen, sortieren, ...)
    opt Nur wenn nötig
        F->>D: Daten lesen oder speichern
        D-->>F: Daten
    end
    F-->>B: HTTP Response (HTML, JSON oder Redirect)
    B->>B: Antwort rendern und anzeigen
```

| Schritt | Wer | Was passiert |
|:---:|---|---|
| 1 | Browser | Sendet einen HTTP Request an den Server, z.B. mit `GET` oder `POST` |
| 2 | Flask | Sucht die passende Route und ruft deren Funktion auf |
| 3 | Flask | **Führt beliebige Logik aus:** Eingaben lesen und prüfen, rechnen, sortieren, Session ändern, ... |
| 4–5 | Datenbank | *Optional:* Daten lesen oder speichern – nur wenn die Route das braucht |
| 6 | Flask | Sendet die Response (HTML, JSON oder Redirect) mit Statuscode an den Browser |
| 7 | Browser | Rendert die Antwort und zeigt sie an |

> 💡 **Tipp:** In den Entwicklertools des Browsers (**F12** → Tab **Netzwerk**) siehst du jeden Request mit Methode, Statuscode und Antwort.

## Beispiele

* **Formular & Flash-Meldungen:** Gib auf der Startseite (`/`) einen Namen ein und sende das Formular ab. Nach dem Redirect erscheint die Meldung einmalig als Popup (`<dialog>`).
* **URL-Parameter:** Öffne `/url-params/Erijon`. Der Name ist Teil des Pfads und wird als Funktionsparameter an die Route übergeben.
* **Query-Parameter:** Öffne `/query-params?sort=year` (oder `name`, `creator`). Mit `request.args` liest Flask die Parameter nach dem `?` aus der URL.
* **GET und POST:** Öffne `/get-post` zunächst normal (GET) und sende anschließend das Formular (POST). Beide Methoden werden an derselben URL unterschieden.
* **Session-Zähler:** Öffne `/session-counter`. Bei jedem Neuladen steigt der Zähler. Flask speichert die Session-Daten standardmäßig in einem signierten Cookie.
* **Fehlerseiten:** Öffne eine unbekannte URL wie `/gibtsnicht` (404) oder `/query-params?sort=xyz` (400 durch `abort()`). `@app.errorhandler` zeigt dann eine eigene Fehlerseite.
* **JSON-API:** Öffne `/api/languages`. Die Route liefert dieselben Daten wie `/query-params`, aber als JSON für JS Logik statt als HTML.

## Weitere Infos

* [flask](https://confluence.prod.zkb.ch/display/AE/Flask)
* [flask](https://www.geeksforgeeks.org/flask-rendering-templates/)
* [venv](https://medium.com/analytics-vidhya/virtual-environments-in-python-186cbd4a1b94)
