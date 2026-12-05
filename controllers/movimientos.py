# controllers/movimientos.py
# Controlador de movimientos (Historia 1: T3 y T4).
# Rutas: GET /movimientos, POST /movimientos, POST /movimientos/importar.
# Recibe la peticion, llama a reglas y datos, y devuelve plantilla o redirige.
# No lleva SQL ni calculos del negocio (esos estan en models/reglas.py).

import csv
import io

from flask import Blueprint, request, render_template, redirect, url_for, flash

from models import reglas, datos

movimientos_bp = Blueprint("movimientos", __name__)


def _render_con_datos(fecha, descripcion, valor, categoria):
    """Re-renderiza el formulario conservando lo que escribio el usuario."""
    mes = reglas.mes_para_lista(reglas.mes_de_fecha(fecha))
    movimientos = datos.consultar_movimientos_del_mes(mes)
    return render_template(
        "movimientos.html",
        mes=mes,
        movimientos=movimientos,
        fecha=fecha,
        descripcion=descripcion,
        valor=valor,
        categoria=categoria,
    )


@movimientos_bp.route("/movimientos", methods=["GET"])
def movimientos():
    """Muestra el formulario, el importador CSV y la lista de un mes (T3, AC 1.1).

    Recibe ?mes=YYYY-MM opcional. Si falta o no tiene formato valido, usa el mes actual.
    """
    mes = reglas.mes_para_lista(request.args.get("mes", ""))
    movimientos = datos.consultar_movimientos_del_mes(mes)
    return render_template("movimientos.html", mes=mes, movimientos=movimientos)


@movimientos_bp.route("/movimientos", methods=["POST"])
def guardar_movimiento():
    """Guarda un movimiento a mano aplicando las reglas del negocio (T3, AC 1.1, 1.3, 1.4)."""
    fecha = request.form.get("fecha", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    valor_raw = request.form.get("valor", "").strip()
    categoria = request.form.get("categoria", "").strip()

    valido, mensaje, movimiento = reglas.preparar_movimiento_manual(
        fecha, descripcion, valor_raw, categoria
    )
    if not valido:
        flash(mensaje, "error")
        return _render_con_datos(fecha, descripcion, valor_raw, categoria)

    datos.guardar_movimiento(**movimiento)
    flash("Movimiento guardado correctamente.", "ok")
    return redirect(url_for("movimientos.movimientos", mes=movimiento["mes"]))


@movimientos_bp.route("/movimientos/importar", methods=["POST"])
def importar_csv():
    """Importa un extracto CSV (separador ;, columnas fecha, descripcion, valor, saldo).

    Cada fila pasa por reglas: se crea como movimiento 'por clasificar' si es valida
    y no es duplicada. Las filas duplicadas se omiten y se cuentan (T4, AC 1.2, 1.4).
    """
    archivo = request.files.get("archivo")
    if not archivo or archivo.filename == "":
        flash("No se selecciono ningun archivo.", "error")
        return redirect(url_for("movimientos.movimientos"))

    try:
        contenido = archivo.read().decode("utf-8")
    except Exception:
        flash("No se pudo leer el archivo. Asegurate de que sea UTF-8.", "error")
        return redirect(url_for("movimientos.movimientos"))

    lector = csv.DictReader(io.StringIO(contenido), delimiter=";")
    importados = 0
    omitidos = 0
    mes_destino = None
    for fila in lector:
        movimiento = reglas.preparar_fila_csv(fila)
        if movimiento is None:
            continue

        valido, _ = reglas.validar_movimiento(**movimiento)
        if not valido:
            omitidos += 1
            continue

        datos.guardar_movimiento(**movimiento)
        importados += 1
        if mes_destino is None:
            mes_destino = movimiento["mes"]

    if mes_destino is None:
        mes_destino = reglas.mes_actual()

    flash(
        f"Se importaron {importados} movimientos como 'por clasificar'. "
        f"Se omitieron {omitidos} por duplicados.",
        "ok",
    )
    return redirect(url_for("movimientos.movimientos", mes=mes_destino))
