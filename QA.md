# QA - Historia 1: Registrar movimientos (revisión 2)

Revisión hecha leyendo el código y los CSV de Insumos. No ejecuté la app ni edité archivos. Verifiqué en el código los defectos de QA.md (revisión 1). Los pasos de clics son para comprobar en http://localhost:5000/movimientos. Hoy es 2026-12-05, así que el mes actual es 2026-12.

Archivos leídos: SPEC.md, AGENTS.md, PLAN.md, NEGOCIO.md, QA.md, BITACORA.md, app.py, controllers/movimientos.py, models/datos.py, models/reglas.py, templates/base.html, templates/movimientos.html, static/estilos.css, requirements.txt, y los tres CSV de Insumos.

## Criterios de aceptación

**1.1: CUMPLE.** El criterio pide guardar el movimiento y mostrarlo en la lista.
- Evidencia: `controllers/movimientos.py`, POST `/movimientos` (líneas 43-60). Guarda con `datos.guardar_movimiento` y redirige a `/movimientos?mes=<mes del movimiento>` (línea 60). GET (líneas 32-40) acepta `?mes=`. `models/reglas.py`, `mes_para_lista` (líneas 25-29). `models/datos.py`, `consultar_movimientos_del_mes` (líneas 55-69). `templates/movimientos.html`: formulario (líneas 27-53), mensaje verde con flash "ok" (líneas 7-13), lista (líneas 66-99).
- Corregido desde QA.md: antes la lista solo mostraba el mes actual. Ahora la redirección lleva al mes guardado.
- Pasos:
  1. Abrir /movimientos. Llenar fecha 2026-12-05, descripción "Prueba", valor 1000, categoría Esenciales. Pulsar "Guardar movimiento". Debe salir el mensaje verde, la URL debe ser /movimientos?mes=2026-12 y la fila debe aparecer en "Movimientos de 2026-12".
  2. Llenar fecha 2026-11-10, descripción "Prueba noviembre", valor 1000, categoría Esenciales. Pulsar Guardar. Debe salir el mensaje verde, la URL debe ser ?mes=2026-11 y la fila debe aparecer en "Movimientos de 2026-11".
  3. Nota: sin `?mes=` la página vuelve al mes actual. No hay selector de mes en la página.

**1.2: NO CUMPLE.** El criterio pide que cada fila del CSV se cree como movimiento "por clasificar" y se muestre en la lista.
- Evidencia: `controllers/movimientos.py`, POST `/movimientos/importar` (líneas 63-108). Usa separador `;` (línea 81), ignora `saldo` y lee fecha, descripcion y valor. `models/reglas.py`, `preparar_fila_csv` (líneas 136-165). Estado "por clasificar" (línea 164). Descarta filas sin fecha, sin valor, con valor cero o no numérico (líneas 149-154).
- Lo que cumple: el archivo `Insumos/extracto_banco_simulado_2026-11 (1).csv` tiene 18 filas válidas y ninguna duplicada. Se crean las 18 como "por clasificar" y la respuesta redirige a `?mes=2026-11`.
- Lo que falla: el archivo `Insumos/extracto_banco_simulado_2026-12 (1).csv` tiene 21 filas. Las filas del 2026-12-16 "Compra fondo de acciones" (-300000) y "Apertura CDT a 90 dias" (-300000) quedan con la misma fecha, categoría de relleno "imprevistos" y valor 300000. Por eso la segunda se omite como duplicado. Se crean 20 y se pierde 1 fila real.
- Pasos:
  1. Abrir /movimientos. En "Importar extracto bancario (CSV)" elegir `Insumos/extracto_banco_simulado_2026-11 (1).csv` y pulsar "Importar movimientos". Debe salir el mensaje verde "Se importaron 18 movimientos como 'por clasificar'. Se omitieron 0 por duplicados.", la URL debe ser ?mes=2026-11 y deben verse 18 filas con la etiqueta "por clasificar".
  2. Elegir `Insumos/extracto_banco_simulado_2026-12 (1).csv` y pulsar Importar. El mensaje debe decir "Se importaron 20" y "Se omitieron 1". La lista de 2026-12 debe mostrar 20 filas. Falla: no aparece "Apertura CDT a 90 dias" del 2026-12-16.

**1.3: NO CUMPLE (parcial).** El criterio pide rechazar un monto negativo o cero con mensaje de error y sin guardar. La Historia 1 registra "a mano o importando un CSV", así que el criterio aplica a los dos caminos.
- Registro manual: CUMPLE. Evidencia: `models/reglas.py`, `validar_valor` (líneas 72-79) rechaza `valor <= 0`. `preparar_movimiento_manual` (líneas 117-133) lo usa. `controllers/movimientos.py` (líneas 54-56) muestra el error con `flash(..., "error")` y no guarda. `templates/movimientos.html` muestra los errores (líneas 15-22).
- Importación CSV: NO CUMPLE. Evidencia: `models/reglas.py`, `preparar_fila_csv` (líneas 152-161) convierte los negativos en positivos con `abs()` y los guarda como gasto, sin error. Las filas con valor cero se descartan sin mensaje (líneas 153-154 y `controllers/movimientos.py`, líneas 86-88).
- Pasos, manual:
  1. Abrir /movimientos. Llenar fecha 2026-12-05, descripción "Prueba", valor -500, categoría Esenciales. Pulsar Guardar. Debe salir el mensaje rojo "El valor debe ser mayor que cero." La fila no debe aparecer en la lista.
  2. Repetir con valor 0. Debe salir el mismo mensaje rojo y no debe guardarse.
  3. Repetir con valor vacío. Debe salir el mensaje rojo "El valor debe ser un numero mayor que cero."
- Pasos, CSV:
  1. Crear un archivo de texto `prueba_negativo.csv` con estas líneas: `fecha;descripcion;valor;saldo` y `2026-12-06;Prueba negativa;-500;0`.
  2. En /movimientos, importar ese archivo. Hoy la app responde con verde, crea un gasto de 500 y no muestra error. Debería mostrar un mensaje de error y no guardar.

**1.4: CUMPLE.** El criterio pide no duplicar un movimiento con la misma fecha, categoría y monto exacto. Se cumple en los dos caminos.
- Evidencia manual: `models/reglas.py`, `existe_duplicado` (líneas 82-94) y su uso en `validar_movimiento` (líneas 97-107), que llama `preparar_movimiento_manual` (línea 130). `controllers/movimientos.py` (líneas 54-56) muestra el error y no guarda.
- Evidencia CSV: `controllers/movimientos.py` (líneas 90-93) llama `reglas.validar_movimiento` y omite los duplicados. Corregido desde QA.md. Reimportar el mismo archivo ya no duplica filas.
- Pasos, manual:
  1. Guardar fecha 2026-12-05, descripción "Mercado", valor 1000, categoría Esenciales. Sale el mensaje verde.
  2. Guardar exactamente lo mismo otra vez. Debe salir el mensaje rojo "Ya existe un movimiento con la misma fecha, categoria y valor." y la lista no debe tener una fila nueva.
- Pasos, CSV:
  1. Importar `Insumos/extracto_banco_simulado_2026-11 (1).csv`. Anotar cuántas filas hay en la lista (18).
  2. Importar el mismo archivo otra vez. El mensaje debe decir "Se importaron 0" y "Se omitieron 18". La lista debe seguir con 18 filas.
- Nota: el 1.4 cumple en el mecanismo. El problema del falso duplicado está en 1.2.

## Reglas de AGENTS.md

- **Solo models/datos.py usa sqlite3: CUMPLE.** Una búsqueda en `*.py`, `*.html` y `*.css` solo encuentra `sqlite3` y SQL en `models/datos.py` (líneas 2, 6, 13, 14, 24, 46, 61, 78, 94, 109).
- **Controladores sin SQL: CUMPLE.** No hay SQL en `controllers/`, `app.py` ni plantillas.
- **Controladores sin cálculos del negocio: CUMPLE CON OBSERVACIONES.** Revisé uno por uno:
  - Tipo (ingreso o gasto): sale de `reglas.tipo_desde_categoria` (líneas 54-56) y `reglas.tipo_desde_valor` (líneas 59-61). El controlador no lo calcula.
  - Mes: sale de `reglas.mes_de_fecha` (líneas 32-39). El controlador solo lo usa (línea 19 y línea 60).
  - Signo y valor absoluto: en `reglas.preparar_fila_csv` (líneas 156-161). Ya no están en el controlador.
  - Categoría de relleno: `reglas.categoria_por_clasificar` (líneas 64-69). Ya no está en el controlador.
  - Descarte de filas: la decisión está en `reglas.preparar_fila_csv` (líneas 149-154). El controlador solo hace `continue` (líneas 86-88), sin contar ni avisar.
  - Conversión de texto a número: `reglas.convertir_valor` (líneas 42-51). El controlador solo hace `.strip()` (líneas 46-49 y 145-147 de reglas).
  - Observaciones leves: en `controllers/movimientos.py`, las líneas 97-101 eligen el mes de la lista a partir de la primera fila importada (`mes_destino`). Eso es una decisión sobre datos y debería estar en reglas. La línea 76 decodifica en UTF-8 y la línea 81 parsea el CSV. Eso es lectura de formato, no negocio.
- **Plantillas sin cálculos: CUMPLE.** `templates/movimientos.html` solo muestra valores. El filtro `replace(' ', '-')` (línea 90) solo arma una clase CSS. Los `{% if %}` (líneas 45-49, 69, 96) solo eligen qué mostrar.
- **Otros: CUMPLE.** `requirements.txt` tiene solo `flask`. `app.py` llama `datos.init_db()` al arrancar (línea 12). `models/reglas.py` no tiene SQL.
- **Lo que no se puede comprobar leyendo el código:** que la app arranque con `python app.py` sin errores, que se vea bien en celular (el CSS tiene reglas para celular en las líneas 280-284 de `static/estilos.css`), el contenido real de `datos.db` y el comportamiento exacto del navegador con valores como `1e400`.

## Defectos que quedan, del más grave al menos grave

1. **Falso duplicado en la importación CSV (nuevo).** Con el extracto 2026-12, "Apertura CDT a 90 dias" se omite porque coincide con "Compra fondo de acciones" en fecha, categoría de relleno y valor. Causa: el CSV no trae categoría y todos los gastos reciben "imprevistos". Falla 1.2 (cada fila) y sobre-bloquea 1.4. Archivo: `models/reglas.py`, líneas 82-94 y 156-163; `controllers/movimientos.py`, líneas 90-93.
2. **El formulario guarda datos inválidos (no corregido, de QA #1).** Se puede guardar fecha vacía (`""`), fecha `2026-02-30`, categoría vacía o inventada, y descripción vacía. `reglas.preparar_movimiento_manual` no valida fecha, categoría ni descripción (`models/reglas.py`, líneas 110-133). El controlador tampoco (`controllers/movimientos.py`, líneas 46-49). Va contra NEGOCIO.md regla 1 y deja datos corruptos en la base.
3. **La importación CSV convierte negativos sin avisar y descarta filas sin aviso (no corregido, de QA #5).** Falla 1.3 en el camino CSV. Falla 1.2 ("cada fila") para filas con valor vacío, cero o no numérico. Archivos: `models/reglas.py`, líneas 149-161; `controllers/movimientos.py`, líneas 85-88.
4. **Categoría de relleno en lo importado (no corregido, de QA #6).** Los movimientos "por clasificar" reciben "imprevistos" o "ingreso" (`models/reglas.py`, líneas 64-69 y 160). Eso puede contar en el saldo del mes como si el usuario lo hubiera clasificado. Hay que decidirlo el equipo humano.
5. **Un solo mes a la vez, sin navegación (parcialmente corregido, de QA #2).** Ya no se pierde la fila después de guardar o importar, porque la redirección va al mes correcto. Pero desde la página no hay forma de ver otros meses salvo escribir `?mes=` en la URL. Viene de la decisión D3 de PLAN.md. Hay que decidirlo el equipo humano.
6. **Importación de archivos de varios meses (nuevo).** `controllers/movimientos.py`, líneas 97-101: solo se muestra el mes de la primera fila. Las filas de otros meses quedan creadas pero no se ven en esa respuesta.
7. **CSV con BOM (no corregido, de QA #8).** `controllers/movimientos.py`, línea 76: se decodifica con `utf-8` (no `utf-8-sig`). Un CSV con BOM pierde la primera columna y no importa nada, sin aviso. Los CSV de Insumos no tienen BOM: comprobé que empiezan con "fec".
8. **Valores decimales e infinitos (no corregido, de QA #7).** `models/reglas.py`, `convertir_valor` (líneas 42-51): `"1500.7"` se trunca a 1500 sin aviso. `int(float(...))` con infinito lanza `OverflowError`, que no se captura. Eso da error 500 (por código, no probado en el navegador). Valores enormes también pueden fallar al guardar en SQLite (no verificado).
9. **Ruta relativa de la base (no corregido, de QA #9).** `models/datos.py`, línea 8: `NOMBRE_BASE = "datos.db"` depende de la carpeta desde donde se arranque.
10. **Modo depuración activo (no corregido, de QA #10).** `app.py`, línea 19: `debug=True`.
11. **Residuos de lógica en el controlador (nuevo, leve).** `controllers/movimientos.py`, líneas 97-101 (elegir mes) y 46-49 (`.strip()`). Ver la sección de reglas de AGENTS.md.

## Corregidos desde QA.md

- **Defecto 2 (lista solo del mes actual): parcialmente corregido.** La redirección ya lleva al mes guardado o importado y GET acepta `?mes=`. Falta navegación entre meses (ver defecto 5).
- **Defecto 3 (CSV sin revisión de duplicados): corregido.** El importador usa `reglas.validar_movimiento` y reimportar no duplica. Pero aparece el falso duplicado (defecto 1).
- **Defecto 4 (lógica del negocio en el controlador): corregido en lo principal.** El tipo, mes, signo, valor absoluto, categoría de relleno, descarte y conversión están en `models/reglas.py`. Quedan residuos leves (defecto 11).
- **Falla 1.1 (guardado de otro mes no aparece): corregido.**
- **Falla 1.2, paso 2 (Insumos de noviembre no aparecen): corregido.**
- **Falla 1.4 CSV (duplicados al reimportar): corregido.**
- **No corregidos:** defectos 1, 3, 5, 6, 7, 8, 9 y 10 de QA.md (en este informe, los defectos 2, 3, 4, 7, 8, 9 y 10).

## Resumen

- **Criterios que cumplen: 2** (1.1 y 1.4).
- **Criterios que no cumplen: 2** (1.2 y 1.3). El 1.3 cumple para el registro manual, pero no para la importación CSV. En QA.md estaba como CUMPLE; lo cambio porque la Historia 1 también registra por CSV.
- **Criterios que no se pueden comprobar leyendo el código: 0** de los cuatro. Quedan sin probar en el navegador: el aspecto en celular, el contenido real de `datos.db` y el comportamiento con valores extremos.

Lista de defectos que quedan, del más grave al menos grave:
1. Falso duplicado en el CSV: se pierde una fila real del extracto 2026-12. (Nuevo)
2. El formulario acepta fecha vacía, fecha inválida, categoría vacía o inventada, y descripción vacía. (No corregido)
3. El CSV convierte negativos sin avisar y descarta filas sin aviso. (No corregido)
4. Categoría de relleno "imprevistos" o "ingreso" en lo importado. (No corregido)
5. Solo se ve un mes a la vez, sin navegación. (Parcial)
6. Un CSV de varios meses solo muestra el mes de la primera fila. (Nuevo)
7. CSV con BOM importa cero filas sin aviso. (No corregido)
8. Decimales truncados en silencio y error 500 con valores infinitos. (No corregido)
9. Ruta relativa de `datos.db`. (No corregido)
10. `debug=True` en app.py. (No corregido)
11. Residuos de lógica en el controlador (elegir mes, `.strip()`). (Nuevo, leve)

Decisiones que necesita el equipo humano: D3 (un solo mes o selector de meses) y qué categoría dar a lo importado por CSV, porque el CSV no trae categoría.

---

# QA - Historia 2: Resumen del mes con regla 50/30/20

Revisión hecha leyendo el código. No ejecuté la app ni edité archivos. Los pasos de clics son para comprobar en http://localhost:5000/. Hoy es 2026-12-05, así que el mes actual es 2026-12. La app solo muestra el mes actual (decisión D3 de PLAN.md).

Archivos leídos: SPEC.md, AGENTS.md, PLAN.md, NEGOCIO.md, QA.md, app.py, controllers/movimientos.py, controllers/resumen.py, models/datos.py, models/reglas.py, templates/base.html, templates/index.html, templates/movimientos.html, static/estilos.css, requirements.txt.

## Criterios de aceptación

**2.1: CUMPLE (con observación).** La página muestra ingresos, esenciales, disfrute, ahorro e inversión, y saldo del mes.
- Evidencia: `controllers/resumen.py`, `resumen()` (líneas 16-35) pasa los totales y el saldo a la plantilla. `templates/index.html`, bloque "cifras" (líneas 25-46) muestra Ingresos, Esenciales, Disfrute, "Ahorro e inversion" y "Saldo del mes". `models/datos.py`, `totales_por_categoria_del_mes` (líneas 119-142) suma por categoría. `models/reglas.py`, `saldo_del_mes` (líneas 168-175) calcula ingresos - (esenciales + disfrute + ahorro + imprevistos).
- Observación: si hay ingresos en 0, `saldo_del_mes` devuelve 0 (líneas 173-174), aunque haya gastos. El saldo no muestra el déficit real. Ver defecto 1.
- Observación: "Imprevistos" no se muestra en la página, pero sí resta en el saldo. Ver defecto 3.
- Pasos:
  1. Abrir /movimientos. Registrar, con fecha 2026-12-01: "Sueldo", 2800000, categoría Ingreso.
  2. Registrar, con fecha 2026-12-02: "Arriendo", 1570000, categoría Esenciales.
  3. Registrar, con fecha 2026-12-03: "Salidas", 250000, categoría Disfrute.
  4. Registrar, con fecha 2026-12-04: "CDT", 900000, categoría Ahorro.
  5. Abrir / (Resumen del mes). Deben verse Ingresos $ 2.800.000, Esenciales $ 1.570.000, Disfrute $ 250.000, Ahorro e inversion $ 900.000 y Saldo del mes $ 80.000.

**2.2: CUMPLE (con observación).** Muestra los porcentajes sobre ingresos con su semáforo.
- Evidencia: `models/reglas.py`, `porcentaje_sobre_ingresos` (líneas 136-143) redondea a 1 decimal. Los semáforos (líneas 153-165) usan el porcentaje sin redondear: esenciales verde si ≤ 50, disfrute verde si ≤ 30, ahorro verde si ≥ 20. `controllers/resumen.py` (líneas 29-34) pasa porcentajes y semáforos. `templates/index.html`, bloque "Regla 50 / 30 / 20" (líneas 48-94): la clase de color `semaforo {{ semaforo_... }}` y la barra salen de datos que llegan del backend.
- Observación: el porcentaje se redondea para mostrar, pero el semáforo usa el valor exacto. Un valor como 50,04 % se muestra "50,0 %" en rojo. Ver defecto 4.
- Pasos (con los datos del paso 1 de 2.1):
  1. Abrir /. Esenciales debe mostrar 56,1 % con semáforo rojo "Revisar".
  2. Disfrute debe mostrar 8,9 % con semáforo verde "En orden".
  3. Ahorro e inversion debe mostrar 32,1 % con semáforo verde "En orden".
  4. Prueba de límite (requiere un mes sin datos, por ejemplo cambiar la fecha del PC a enero 2027 y reabrir localhost:5000; no hay forma de borrar movimientos en la app): registrar un Ingreso de 1000000 y un Esenciales de 500000 con fechas de ese mes. Esenciales debe mostrar 50,0 % verde. Luego registrar un Esenciales de 500001 (otra fecha). Debe mostrar 50,0 % en rojo, lo que se ve raro para el usuario.

**2.3: CUMPLE (en los números).** Sin movimientos del mes muestra ceros.
- Evidencia: `models/datos.py`, `totales_por_categoria_del_mes` (líneas 127 y 138-139) empieza en 0 para las 5 categorías. `models/reglas.py`, `porcentaje_sobre_ingresos` (líneas 141-142) devuelve 0.0 sin ingresos. `saldo_del_mes` (líneas 173-174) devuelve 0. `templates/index.html` muestra $ 0 y 0,0 % (líneas 28-44, 60, 74, 88). La nota de la línea 96 dice lo mismo.
- No definido por el criterio: el color de los semáforos sin movimientos. Ahorro sale rojo y esenciales y disfrute salen verdes. Ver punto de decisión 1.
- Pasos:
  1. Cambiar la fecha del PC a un mes sin movimientos (por ejemplo enero 2027) y reabrir http://localhost:5000/.
  2. Deben verse $ 0 en Ingresos, Esenciales, Disfrute, Ahorro e inversion y Saldo del mes.
  3. Deben verse 0,0 % en los tres indicadores.
  4. Volver la fecha del PC a la correcta.

## Reglas de AGENTS.md

- **Solo models/datos.py usa sqlite3: CUMPLE.** La búsqueda en todo el proyecto muestra `import sqlite3` y las consultas SQL solo en `models/datos.py` (líneas 6, 13-14, 23-155). Ningún controlador, plantilla ni `reglas.py` usa sqlite3 ni SQL.
- **Controladores sin SQL: CUMPLE.** `controllers/resumen.py` no tiene SQL. Solo llama a `reglas.mes_actual()`, `datos.totales_por_categoria_del_mes()` y `reglas.resumen_del_mes()`, y pasa los valores a la plantilla (líneas 16-35).
- **Controladores sin cálculos del negocio:** `controllers/resumen.py` CUMPLE. `controllers/movimientos.py` CUMPLE CON OBSERVACIONES (heredado de la Historia 1, ver QA.md): líneas 97-101 eligen el mes a partir de la primera fila importada (decisión sobre datos); líneas 86-93 deciden descartar y contar filas; líneas 46-49 hacen `.strip()` (formato, aceptable).
- **Plantillas sin cálculos: CUMPLE CON OBSERVACIONES.** `templates/index.html` no tiene sumas, restas, comparaciones de porcentajes ni `{% set %}`. Sus macros solo dan formato (`pesos`, `porcentaje`, líneas 4-10). Hay dos cosas a revisar:
  - La macro `etiqueta_semaforo` (líneas 12-14) elige el texto "En orden" o "Revisar" comparando el estado `s == "verde"`. No es un cálculo de porcentajes, pero sí es una decisión de presentación. Es leve.
  - La barra usa `width: {{ porcentaje_... }}%` (líneas 62, 76, 90) con el porcentaje crudo. Si pasa de 100 %, el CSS la recorta. No calcula nada.
  - `templates/movimientos.html` solo tiene el filtro `replace` para una clase CSS (línea 90).

## Puntos de decisión (no corregidos, para el equipo humano)

1. **Sin movimientos, el semáforo de ahorro sale rojo.** `reglas.py`, líneas 148-149 y 163-165: sin ingresos, el porcentaje es 0 y 0 < 20, así que sale rojo. Esenciales y disfrute salen verdes con 0 %. AC 2.3 pide ceros, pero no dice el color. Hay que decidir un color neutro o un texto de "sin datos".
2. **Gastos sin ingresos: porcentajes en 0 y saldo en 0.** `reglas.py`, líneas 141-142 y 173-174. Esenciales sale verde "En orden" aunque el usuario gastó todo. El saldo sale $ 0 en vez de negativo.
3. **Los movimientos "por clasificar" entran en las sumas.** `models/datos.py`, líneas 122 y 131-136: el SQL no filtra por `estado`. Además, la importación asigna "imprevistos" a los gastos y "ingreso" a los ingresos (`reglas.py`, líneas 64-69). Por eso un CSV cambia ingresos, porcentajes y saldo sin que el usuario haya clasificado nada.

## Defectos, del más grave al menos grave

1. **Gastos sin ingresos dan saldo $0 y semáforo verde engañoso (2.1, 2.2).** `reglas.py`, líneas 141-142 y 173-174; `reglas.py`, líneas 155-165. El saldo oculta un déficit real. Causa: el cálculo se hace solo si hay ingresos. (Decisión 2)
2. **Lo importado por CSV entra en las sumas sin clasificar (2.1, 2.2).** `datos.py`, líneas 122 y 131-136; `reglas.py`, líneas 64-69 y 225-231. Un gasto importado cuenta como "imprevistos" y reduce el saldo. Un ingreso importado cuenta como "ingreso" y cambia los porcentajes. Es la decisión 3.
3. **Saldo no se puede comprobar a mano con lo que se muestra (2.1).** `index.html`, líneas 25-46: no aparece Imprevistos, pero `reglas.py`, línea 175, lo resta. Ingresos - Esenciales - Disfrute - Ahorro no da el saldo si hay imprevistos.
4. **Semáforo y número mostrado no coinciden en el límite (2.2).** `reglas.py`, línea 143 (redondeo a 1 decimal) frente a líneas 155-165 (valor exacto). Un 50,04 % se muestra "50,0 %" en rojo, y un 19,96 % se muestra "20,0 %" en rojo.
5. **Semáforo sin movimientos sale rojo para ahorro (2.3).** `reglas.py`, líneas 163-165. Decisión 1. El criterio no dice qué color usar.
6. **Plantilla decide el texto del semáforo (AGENTS, leve).** `index.html`, líneas 12-14. Podría venir del backend.
7. **Herencia de la Historia 1 (AGENTS, leve).** `controllers/movimientos.py`, líneas 97-101 y 86-93, tienen decisiones de negocio. Ver QA.md.
8. **`debug=True` en app.py (heredado, leve en este alcance).** `app.py`, línea 21.
9. **Textos sin tildes en español (leve).** `index.html`: "inversion", "Descripcion" en `movimientos.html`, "Categoria", "Aun no hay". No afecta a la lógica.
10. **Mes fijo: solo el mes actual (decisión D3).** `controllers/resumen.py`, línea 16. Impide ver meses pasados y dificulta probar 2.3 sin cambiar la fecha del PC.

Nota: no comprobé el aspecto en celular ni el comportamiento real del navegador. Eso necesita una prueba visual.

## Resumen

- **Criterios que cumplen: 3** (2.1, 2.2 y 2.3). Las observaciones de arriba no cambian el resultado. En 2.1 y 2.2 aparecen con gastos sin ingresos y con movimientos "por clasificar".
- **Criterios que no cumplen: 0.**
- **Criterios que no se pueden comprobar leyendo el código: 0.** El aspecto en celular y el color real en el navegador quedan sin probar.

Defectos, del más grave al menos grave:
1. Gastos sin ingresos dan saldo $0 y semáforo verde engañoso.
2. Lo importado por CSV entra en las sumas sin clasificar (decisión 3).
3. Saldo no reconciliable: imprevistos no se muestran pero restan.
4. Semáforo y número mostrado no coinciden en el límite (50,04 % y 19,96 %).
5. Semáforo sin movimientos sale rojo para ahorro (decisión 1).
6. Plantilla decide el texto del semáforo (AGENTS, leve).
7. Herencia de la Historia 1 en controllers/movimientos.py (AGENTS, leve).
8. `debug=True` en app.py (heredado).
9. Textos sin tildes.
10. Solo el mes actual, sin navegación (decisión D3).

Decisiones que necesita el equipo humano: (1) color de los semáforos sin movimientos; (2) qué mostrar con gastos y sin ingresos; (3) si lo importado cuenta en el resumen antes de clasificarlo.
