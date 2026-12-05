# app.py
# Crea la app de Flask, registra los controladores, inicializa la base y arranca.

from flask import Flask
from models import datos
from controllers.movimientos import movimientos_bp
from controllers.resumen import resumen_bp

app = Flask(__name__)
app.secret_key = "dev-cambiar-en-produccion"

# Inicializa la base de datos al arrancar si no existe.
datos.init_db()

# Registra controladores (rutas).
app.register_blueprint(movimientos_bp)
app.register_blueprint(resumen_bp)


if __name__ == "__main__":
    app.run(host="localhost", port=5000, debug=True)
