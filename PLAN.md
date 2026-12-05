# PLAN.md

Plan de construcción derivado de SPEC.md. Las decisiones marcadas como D1-D3 son propuestas a aprobar por el equipo humano.

## 1. Archivos

- **app.py**: Crea la app de Flask en la variable `app`, registra los controladores (rutas `/` y `/movimientos`), inicializa la base de datos al arrancar si no existe y arranca el servidor en `localhost:5000`.
- **controllers/**: Controladores que reciben cada clic. Reciben la petición, llaman al modelo y devuelven una plantilla o redirigen. No llevan SQL.
  - `controllers/movimientos.py`: rutas de `/movimientos` (GET formulario + lista + importador; POST guardar movimiento manual; POST `/movimientos/importar` importar CSV).
  - `controllers/resumen.py`: ruta de `/` (resumen del mes con totales, porcentajes, semáforo y colchón).
- **models/datos.py**: Modelo, parte de datos. Único archivo que usa `sqlite3`. Crea la tabla `movimientos`, inicia `datos.db` sola al arrancar, inserta movimientos y consulta movimientos del mes y totales por categoría.
- **models/reglas.py**: Modelo, parte de reglas. Cálculos y validaciones del negocio (monto positivo, no duplicados, porcentajes 50/30/20, semáforo, saldo, colchón). Sin SQL.
- **templates/**: Vistas en Jinja2. Solo muestran lo que reciben; no calculan. Todas extienden `base.html`.
  - `templates/base.html`: plantilla base del kit de diseño (no se reescribe).
  - `templates/index.html`: página `/`, resumen del mes.
  - `templates/movimientos.html`: página `/movimientos`, formulario, importador CSV y lista.
- **static/estilos.css**: Apariencia de la app (kit de diseño, no se reescribe). Debe verse bien en celular.
- **requirements.txt**: Solo `flask`.

## 2. Datos

Tabla **movimientos** (base `datos.db`, creada sola al arrancar):

| Campo | Tipo | Ejemplo |
|-------|------|---------|
| id | entero, clave primaria, autoincremental | 1 |
| fecha | texto YYYY-MM-DD | 2026-01-15 |
| tipo | texto ("ingreso" o "gasto") | gasto |
| categoria | texto ("ingreso", "esenciales", "disfrute", "ahorro", "imprevistos") | esenciales |
| valor | entero, pesos COP, siempre > 0 | 900000 |
| descripcion | texto | arriendo enero |
| mes | texto YYYY-MM, se deriva de la fecha | 2026-01 |
| estado | texto ("clasificado" o "por clasificar") | clasificado |

Fila completa ejemplo: id=1, fecha=2026-01-15, tipo=gasto, categoria=esenciales, valor=900000, descripcion="arriendo enero", mes=2026-01, estado=clasificado.

## 3. Tareas

Historia 1: Registrar movimientos (manual + CSV importador + lista)
- [x] T1 (datos) — models/datos.py: crear tabla `movimientos`, `init_db` que se ejecuta al arrancar, insertar movimiento y consultar movimientos del mes. → AC 1.1, 1.2; base se crea sola.
- [x] T2 (backend) — models/reglas.py: validar que el valor sea mayor que cero y que no exista movimiento con misma fecha + categoría + valor. → AC 1.3, 1.4.
- [x] T3 (backend) — controllers/movimientos.py: ruta `/movimientos` GET (formulario + lista) y POST (guardar manual aplicando reglas). → AC 1.1, 1.3, 1.4.
- [x] T4 (backend) — controllers/movimientos.py: ruta POST `/movimientos/importar` que lee CSV separador `;` con columnas fecha, descripcion, valor, saldo (saldo se ignora), crea cada fila con estado "por clasificar" y mes derivado de la fecha. → AC 1.2.
- [x] T5 (frontend) — templates/movimientos.html: formulario (fecha, descripción, valor, categoría), botón importar CSV, lista de movimientos y mensajes de error; extiende base.html. → AC 1.1 a 1.4.

Historia 2: Resumen del mes con regla 50/30/20 y semáforo
- [x] T6 (datos) — models/datos.py: consultas para totales del mes actual por categoría (ingresos, esenciales, disfrute, ahorro, imprevistos). → AC 2.1, 2.3.
- [x] T7 (backend) — models/reglas.py: calcular porcentajes esenciales/disfrute/ahorro sobre ingresos, semáforo verde/rojo (esenciales ≤50, disfrute ≤30, ahorro ≥20) y saldo del mes; ceros si no hay movimientos. → AC 2.1, 2.2, 2.3.
- [x] T8 (backend) — controllers/resumen.py: ruta `/` que combina datos y reglas y pasa todo a la plantilla. → AC 2.1, 2.2, 2.3.
- [x] T9 (frontend) — templates/index.html: mostrar totales, porcentajes con semáforo por categoría y saldo; mostrar ceros si no hay movimientos del mes; extiende base.html. → AC 2.1, 2.2, 2.3.

Historia 3: Colchón de emergencia
- [ ] T10 (backend) — models/reglas.py: calcular monto del colchón (suma categoría "ahorro" del mes, estado clasificado), meses cubiertos = colchón / esenciales del mes, indicador verde (3-6 meses) o rojo (<3 meses), 0 si no hay. → AC 3.1, 3.2, 3.3.
- [ ] T11 (frontend) — templates/index.html: mostrar monto del colchón acumulado y meses cubiertos con indicador verde/rojo; 0 y 0 si no hay colchón. → AC 3.1, 3.2, 3.3.

Total: 11 tareas. Orden de construcción: datos (T1, T6) → backend (T2, T3, T4, T7, T8, T10) → frontend (T5, T9, T11).

Resumen de tareas: T1 datos crea la tabla; T2 backend valida monto y duplicados; T3 backend guarda manual; T4 backend importa CSV; T5 frontend formulario/lista; T6 datos totales del mes; T7 backend porcentajes y semáforo; T8 backend ruta resumen; T9 frontend resumen; T10 backend colchón; T11 frontend colchón.

## 4. Decisiones

- **D1 (categorías y colchón):** Uso solo las 5 categorías de SPEC sección 6 (ingreso, esenciales, disfrute, ahorro, imprevistos). Colchón, renta fija y renta variable NO son categorías separadas; el monto del colchón se deriva de la suma de movimientos de categoría "ahorro". Justificación: SPEC sección 6 no incluye esas 3 categorías y las deja como pregunta abierta #1; NEGOCIO.md define el colchón como un tipo de ahorro. No agrego lo que no está en SPEC.
- **D2 (CSV):** La fecha del CSV se espera en formato YYYY-MM-DD (como el campo fecha de SPEC); la columna `saldo` se lee pero no se guarda porque no es campo de la tabla. Justificación: SPEC solo pide crear el movimiento con fecha, descripción y valor.
- **D3 (mes):** La app muestra solo el mes actual (mes de hoy, YYYY-MM) en el resumen y la lista; no hay cambiador de mes. Justificación: SPEC alcance excluye comparativos de varios meses (pregunta abierta #5) y la historia 1 debe poder construirse y probarse sola.