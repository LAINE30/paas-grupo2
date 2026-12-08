import os, sqlite3
from flask import Flask

app = Flask(__name__)
DB = os.path.join(os.environ.get("DATA_DIR", "/app/storage"), "visitas.db")

@app.get("/")
def index():
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS v (id INTEGER PRIMARY KEY)")
        c.execute("INSERT INTO v DEFAULT VALUES")
        total = c.execute("SELECT COUNT(*) FROM v").fetchone()[0]
    msg = os.environ.get("MENSAJE", "Hola PaaS")
    app.logger.warning("visita %s", total)
    return f"<h1>{msg}</h1><p>Version 1 - visitas: {total}</p>"
