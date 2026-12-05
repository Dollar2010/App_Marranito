# controllers/resumen.py
# Controlador del resumen del mes (Historia 2: T8).
# Ruta: GET /. Recibe la peticion, pide totales a datos, calculos a reglas
# y devuelve la plantilla. No lleva SQL ni calculos del negocio.

from flask import Blueprint, render_template

from models import reglas, datos

resumen_bp = Blueprint("resumen", __name__)


@resumen_bp.route("/", methods=["GET"])
def resumen():
    """Muestra el resumen del mes actual con regla 50/30/20 y semaforos (AC 2.1, 2.2, 2.3)."""
    mes = reglas.mes_actual()
    totales = datos.totales_por_categoria_del_mes(mes)
    calculos = reglas.resumen_del_mes(totales)

    return render_template(
        "index.html",
        mes=mes,
        ingreso=totales["ingreso"],
        esenciales=totales["esenciales"],
        disfrute=totales["disfrute"],
        ahorro=totales["ahorro"],
        imprevistos=totales["imprevistos"],
        saldo=calculos["saldo"],
        porcentaje_esenciales=calculos["porcentaje_esenciales"],
        porcentaje_disfrute=calculos["porcentaje_disfrute"],
        porcentaje_ahorro=calculos["porcentaje_ahorro"],
        semaforo_esenciales=calculos["semaforo_esenciales"],
        semaforo_disfrute=calculos["semaforo_disfrute"],
        semaforo_ahorro=calculos["semaforo_ahorro"],
    )
