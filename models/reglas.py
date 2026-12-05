# models/reglas.py
# Reglas y validaciones del negocio (Historia 1).
# Aqui van los calculos y validaciones. SIN SQL: las consultas a la base
# se hacen con las funciones de models/datos.py.

import re
from datetime import date

from models import datos

# Formato de mes YYYY-MM (mes 01 a 12).
_FORMATO_MES = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def mes_actual():
    """Devuelve el mes de hoy en formato YYYY-MM."""
    return date.today().strftime("%Y-%m")


def mes_valido(texto):
    """Devuelve True si el texto tiene formato YYYY-MM (AC 1.1, 1.2)."""
    return bool(texto) and _FORMATO_MES.match(texto) is not None


def mes_para_lista(texto):
    """Devuelve el mes a mostrar en la lista: el pedido si es valido, si no el mes actual."""
    if mes_valido(texto):
        return texto
    return mes_actual()


def mes_de_fecha(fecha):
    """Devuelve el mes (YYYY-MM) a partir de una fecha YYYY-MM-DD.

    Si la fecha es muy corta, usa el mes actual.
    """
    if len(fecha) >= 7:
        return fecha[:7]
    return mes_actual()


def convertir_valor(texto):
    """Convierte un texto a entero. Devuelve None si no es numerico."""
    try:
        return int(texto)
    except (ValueError, TypeError):
        pass
    try:
        return int(float(texto))
    except (ValueError, TypeError):
        return None


def tipo_desde_categoria(categoria):
    """El tipo es 'ingreso' si la categoria es ingreso; si no, 'gasto'."""
    return "ingreso" if categoria == "ingreso" else "gasto"


def tipo_desde_valor(valor):
    """El tipo sale del signo del valor: positivo = ingreso, negativo = gasto."""
    return "ingreso" if valor > 0 else "gasto"


def categoria_por_clasificar(tipo):
    """Categoria de relleno para un movimiento 'por clasificar'.

    Ingreso -> 'ingreso'; gasto -> 'imprevistos'.
    """
    return "ingreso" if tipo == "ingreso" else "imprevistos"


def validar_valor(valor):
    """Valida que el valor sea mayor que cero (AC 1.3).

    Devuelve (valido, mensaje_error). Si es valido, mensaje_error es None.
    """
    if valor is None or valor <= 0:
        return False, "El valor debe ser mayor que cero."
    return True, None


def existe_duplicado(fecha, categoria, valor):
    """Devuelve True si ya existe un movimiento con la misma fecha,
    categoria y valor exacto (AC 1.4). Consulta con models/datos.py."""
    mes = fecha[:7]  # YYYY-MM a partir de YYYY-MM-DD
    movimientos = datos.consultar_movimientos_del_mes(mes)
    for movimiento in movimientos:
        if (
            movimiento["fecha"] == fecha
            and movimiento["categoria"] == categoria
            and movimiento["valor"] == valor
        ):
            return True
    return False


def validar_movimiento(fecha, tipo, categoria, valor, descripcion, mes, estado):
    """Valida un movimiento antes de guardarlo.

    Devuelve (valido, mensaje_error).
    """
    valido, mensaje = validar_valor(valor)
    if not valido:
        return False, mensaje
    if existe_duplicado(fecha, categoria, valor):
        return False, "Ya existe un movimiento con la misma fecha, categoria y valor."
    return True, None


def preparar_movimiento_manual(fecha, descripcion, valor_texto, categoria):
    """Arma un movimiento a mano desde los datos del formulario.

    Devuelve (valido, mensaje_error, movimiento). Si no es valido,
    movimiento es None. Si es valido, movimiento es un diccionario con
    las claves: fecha, tipo, categoria, valor, descripcion, mes, estado.
    """
    valor = convertir_valor(valor_texto)
    if valor is None:
        return False, "El valor debe ser un numero mayor que cero.", None

    movimiento = {
        "fecha": fecha,
        "tipo": tipo_desde_categoria(categoria),
        "categoria": categoria,
        "valor": valor,
        "descripcion": descripcion,
        "mes": mes_de_fecha(fecha),
        "estado": "clasificado",
    }
    valido, mensaje = validar_movimiento(**movimiento)
    if not valido:
        return False, mensaje, None
    return True, None, movimiento


def porcentaje_sobre_ingresos(monto, ingresos):
    """Devuelve monto / ingresos * 100, redondeado a 1 decimal (AC 2.2).

    Si no hay ingresos (0) devuelve 0.0 (AC 2.3).
    """
    if ingresos <= 0:
        return 0.0
    return round(monto * 100 / ingresos, 1)


def _porcentaje_exacto(monto, ingresos):
    """Porcentaje sin redondear, para comparar contra los limites del semaforo."""
    if ingresos <= 0:
        return 0.0
    return monto * 100 / ingresos


def semaforo_esenciales(monto, ingresos):
    """Esenciales: verde si <= 50 %, rojo si > 50 % (AC 2.2)."""
    return "verde" if _porcentaje_exacto(monto, ingresos) <= 50 else "rojo"


def semaforo_disfrute(monto, ingresos):
    """Disfrute: verde si <= 30 %, rojo si > 30 % (AC 2.2)."""
    return "verde" if _porcentaje_exacto(monto, ingresos) <= 30 else "rojo"


def semaforo_ahorro(monto, ingresos):
    """Ahorro e inversion: verde si >= 20 %, rojo si < 20 % (AC 2.2)."""
    return "verde" if _porcentaje_exacto(monto, ingresos) >= 20 else "rojo"


def saldo_del_mes(ingresos, esenciales, disfrute, ahorro, imprevistos):
    """Saldo del mes = ingresos - (esenciales + disfrute + ahorro + imprevistos) (AC 2.1).

    Si no hay ingresos ni movimientos, el saldo es 0 (AC 2.3).
    """
    if ingresos <= 0:
        return 0
    return ingresos - (esenciales + disfrute + ahorro + imprevistos)


def resumen_del_mes(totales):
    """Calcula porcentajes, semaforos y saldo a partir de los totales por categoria.

    totales: dict con las claves ingreso, esenciales, disfrute, ahorro, imprevistos
    (enteros COP), como lo devuelve datos.totales_por_categoria_del_mes.
    Devuelve un dict con: porcentaje_esenciales, porcentaje_disfrute,
    porcentaje_ahorro, semaforo_esenciales, semaforo_disfrute, semaforo_ahorro, saldo.
    Sin ingresos (o sin movimientos), los porcentajes y el saldo son 0 (AC 2.3).
    """
    ingresos = totales["ingreso"]
    esenciales = totales["esenciales"]
    disfrute = totales["disfrute"]
    ahorro = totales["ahorro"]
    imprevistos = totales["imprevistos"]
    return {
        "porcentaje_esenciales": porcentaje_sobre_ingresos(esenciales, ingresos),
        "porcentaje_disfrute": porcentaje_sobre_ingresos(disfrute, ingresos),
        "porcentaje_ahorro": porcentaje_sobre_ingresos(ahorro, ingresos),
        "semaforo_esenciales": semaforo_esenciales(esenciales, ingresos),
        "semaforo_disfrute": semaforo_disfrute(disfrute, ingresos),
        "semaforo_ahorro": semaforo_ahorro(ahorro, ingresos),
        "saldo": saldo_del_mes(ingresos, esenciales, disfrute, ahorro, imprevistos),
    }


def preparar_fila_csv(fila):
    """Convierte una fila del extracto CSV en un movimiento 'por clasificar'.

    La fila viene como diccionario (columnas fecha, descripcion, valor, saldo).
    La columna saldo se ignora. Devuelve el movimiento como diccionario
    (claves: fecha, tipo, categoria, valor, descripcion, mes, estado),
    o None si la fila no sirve (sin fecha, sin valor, valor no numerico o cero).
    El valor se guarda siempre positivo.
    """
    fecha = (fila.get("fecha") or "").strip()
    descripcion = (fila.get("descripcion") or "").strip()
    valor_raw = (fila.get("valor") or "").strip()

    if not fecha or not valor_raw:
        return None

    valor_original = convertir_valor(valor_raw)
    if valor_original is None or valor_original == 0:
        return None

    tipo = tipo_desde_valor(valor_original)
    return {
        "fecha": fecha,
        "tipo": tipo,
        "categoria": categoria_por_clasificar(tipo),
        "valor": abs(valor_original),
        "descripcion": descripcion,
        "mes": mes_de_fecha(fecha),
        "estado": "por clasificar",
    }
