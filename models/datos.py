# models/datos.py
# Modelo de datos en memoria (sin base de datos).
# Los movimientos viven en una lista del módulo: se pierden al reiniciar la app.
# Motivo: Vercel no permite escribir archivos de base de datos de forma persistente.

import itertools

_movimientos = []
_contador_id = itertools.count(1)

CATEGORIAS_RESUMEN = ("ingreso", "esenciales", "disfrute", "ahorro", "imprevistos")


def init_db():
    """Se mantiene para que app.py siga funcionando. No hace nada: la lista ya existe."""
    pass


def _buscar(id_movimiento):
    """Devuelve el movimiento interno con ese id o None. Uso interno: no es una copia."""
    for movimiento in _movimientos:
        if movimiento["id"] == id_movimiento:
            return movimiento
    return None


def guardar_movimiento(fecha, tipo, categoria, valor, descripcion, mes, estado):
    """Guarda un nuevo movimiento y devuelve su id."""
    id_nuevo = next(_contador_id)
    _movimientos.append({
        "id": id_nuevo,
        "fecha": fecha,
        "tipo": tipo,
        "categoria": categoria,
        "valor": int(valor),
        "descripcion": descripcion,
        "mes": mes,
        "estado": estado,
    })
    return id_nuevo


def consultar_movimientos_del_mes(mes):
    """Devuelve los movimientos de un mes (YYYY-MM), ordenados por fecha y luego id, descendente."""
    del_mes = [dict(m) for m in _movimientos if m["mes"] == mes]
    return sorted(del_mes, key=lambda m: (m["fecha"], m["id"]), reverse=True)


def obtener_movimiento_por_id(id_movimiento):
    """Devuelve un movimiento por su id o None si no existe."""
    movimiento = _buscar(id_movimiento)
    return dict(movimiento) if movimiento else None


def actualizar_movimiento(id_movimiento, fecha, tipo, categoria, valor, descripcion, mes, estado):
    """Actualiza un movimiento existente. Devuelve True si se actualizó, False si no existe."""
    movimiento = _buscar(id_movimiento)
    if movimiento is None:
        return False
    movimiento.update({
        "fecha": fecha,
        "tipo": tipo,
        "categoria": categoria,
        "valor": int(valor),
        "descripcion": descripcion,
        "mes": mes,
        "estado": estado,
    })
    return True


def borrar_movimiento(id_movimiento):
    """Borra un movimiento por su id. Devuelve True si se borró, False si no existe."""
    movimiento = _buscar(id_movimiento)
    if movimiento is None:
        return False
    _movimientos.remove(movimiento)
    return True


def totales_por_categoria_del_mes(mes):
    """Suma el valor de los movimientos del mes (YYYY-MM) por categoría.

    Incluye todos los estados (clasificado y por clasificar); el backend decide.
    Devuelve siempre las 5 categorías como enteros en pesos COP, en 0 si no hay
    movimientos. Ejemplo: {"ingreso": 2800000, "esenciales": 1570000,
    "disfrute": 250000, "ahorro": 900000, "imprevistos": 0}.
    """
    totales = {categoria: 0 for categoria in CATEGORIAS_RESUMEN}
    for movimiento in _movimientos:
        if movimiento["mes"] == mes and movimiento["categoria"] in totales:
            totales[movimiento["categoria"]] += movimiento["valor"]
    return totales


def totales_por_clasificar_del_mes(mes):
    """Cuenta y suma los movimientos del mes (YYYY-MM) con estado "por clasificar".

    Devuelve {"cantidad": int, "valor": int}; en 0 si no hay movimientos.
    Ejemplo: {"cantidad": 18, "valor": 4350000}.
    """
    cantidad = 0
    valor = 0
    for movimiento in _movimientos:
        if movimiento["mes"] == mes and movimiento["estado"] == "por clasificar":
            cantidad += 1
            valor += movimiento["valor"]
    return {"cantidad": cantidad, "valor": valor}
