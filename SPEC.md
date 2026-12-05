# SPEC.md

## 1. Problema
Una persona que vive de su sueldo en Colombia no sabe en qué se le va la plata ni si está ahorrando lo suficiente, porque lleva sus finanzas en la cabeza o en notas del celular. Necesita una app sencilla para registrar ingresos y gastos, ver si cumple la regla 50/30/20 y saber cuántos meses de gastos esenciales cubre su colchón de emergencia.

## 2. Usuarios
Una sola persona que usa la app desde su computador. No hay usuarios ni contraseñas.

## 3. Historias de usuario
1. Como usuario quiero registrar ingresos y gastos a mano o importando un CSV del banco para tener controlado cada movimiento del mes.
2. Como usuario quiero ver el resumen del mes con la regla 50/30/20 y un semáforo por categoría para saber si me paso del presupuesto.
3. Como usuario quiero ver cuántos meses de gastos esenciales cubre mi colchón de emergencia para saber si estoy protegido ante imprevistos.

## 4. Criterios de aceptación

### Historia 1: Registrar movimientos
1.1 CUANDO el usuario abre /movimientos, llena el formulario con fecha, descripción, valor y categoría válidos, y lo envía EL SISTEMA DEBE guardar el movimiento y mostrarlo en la lista de movimientos.
1.2 CUANDO el usuario importa un archivo CSV con separador punto y coma y columnas fecha, descripcion, valor y saldo EL SISTEMA DEBE crear cada fila como un movimiento con estado "por clasificar" y mostrarlo en la lista.
1.3 SI el usuario intenta registrar un movimiento con monto negativo o cero ENTONCES EL SISTEMA DEBE mostrar un mensaje de error y no guardar el movimiento.
1.4 SI el usuario intenta registrar un movimiento con la misma fecha, categoría y monto exacto que uno ya existente ENTONCES EL SISTEMA DEBE mostrar un mensaje de error y no duplicarlo.

### Historia 2: Resumen del mes con regla 50/30/20
2.1 CUANDO el usuario abre la página de inicio / EL SISTEMA DEBE mostrar el resumen del mes con el total de ingresos, gastos esenciales, disfrute y ahorro/inversión, y el saldo del mes.
2.2 CUANDO hay movimientos del mes EL SISTEMA DEBE mostrar el porcentaje de esenciales sobre ingresos (semáforo verde si ≤ 50 %, rojo si > 50 %), el porcentaje de disfrute sobre ingresos (verde si ≤ 30 %, rojo si > 30 %), y el porcentaje de ahorro e inversión sobre ingresos (verde si ≥ 20 %, rojo si < 20 %).
2.3 SI no hay movimientos del mes ENTONCES EL SISTEMA DEBE mostrar ceros en todos los totales y porcentajes del resumen.

### Historia 3: Colchón de emergencia
3.1 CUANDO el usuario abre el resumen EL SISTEMA DEBE mostrar el monto total del colchón acumulado y cuántos meses de gastos esenciales cubre.
3.2 CUANDO el colchón cubre entre 3 y 6 meses de gastos esenciales del mes EL SISTEMA DEBE mostrar el indicador de colchón en verde; si cubre menos de 3 meses EL SISTEMA DEBE mostrarlo en rojo.
3.3 SI no hay colchón registrado ENTONCES EL SISTEMA DEBE mostrar 0 como monto del colchón y 0 meses cubiertos.

## 5. Alcance
Entra en la versión 1:
- Registro manual de ingresos y gastos con fecha, descripción, valor y categoría.
- Importación de extracto bancario en CSV (separador punto y coma, columnas fecha, descripcion, valor, saldo) con movimientos creados en estado "por clasificar".
- Resumen del mes con regla 50/30/20 y semáforo verde/rojo por categoría (esenciales, disfrute, ahorro e inversión).
- Cálculo del colchón de emergencia y meses de gastos esenciales cubiertos.
- Persistencia en SQLite (datos.db) que se crea sola al arrancar si no existe.
- Páginas: / (resumen del mes) y /movimientos (formulario, importador CSV, lista).

NO entra en la versión 1:
- Usuarios y contraseñas.
- Conexión automática con bancos o importación automática de extractos.
- Pagos o transacciones bancarias reales.
- Varios dispositivos o sincronización.
- Gráficos avanzados o comparativos de varios meses.
- Recordatorios por correo o WhatsApp.
- Recomendaciones de inversión o asesoría automatizada.
- Metas de ahorro personalizadas (viaje, casa, carro).

## 6. Datos
Tabla movimientos:
- id: entero, clave primaria, autoincremental.
- fecha: fecha del movimiento (YYYY-MM-DD).
- tipo: texto ("ingreso" o "gasto").
- categoria: texto ("ingreso", "esenciales", "disfrute", "ahorro", "imprevistos").
- valor: entero (monto en pesos colombianos, siempre positivo).
- descripcion: texto.
- mes: texto (formato YYYY-MM, se deriva de la fecha).
- estado: texto ("clasificado" o "por clasificar").

La base de datos se llama datos.db y se crea sola al arrancar si no existe. Solo models/datos.py usa sqlite3.

## 7. Definición de terminado
- Todos los criterios de aceptación cumplen y se verifican haciendo clic en el navegador.
- Los datos se guardan en datos.db y siguen ahí al cerrar la app y volver a abrirla.
- La app arranca sin errores con `python app.py` y se abre en http://localhost:5000.
- No hay SQL en los controladores ni en las plantillas; los cálculos y validaciones del negocio van en models/reglas.py.

## 8. Preguntas abiertas
1. ¿Las categorías colchón, renta fija y renta variable deben ser categorías separadas de los movimientos o se integran dentro de ahorro/inversión?
2. ¿El monto del colchón se calcula como la suma de movimientos de categoría ahorro o se captura como un monto acumulado aparte?
3. ¿Qué formato de fecha espera el CSV del banco (YYYY-MM-DD, DD/MM/AAAA, otro)?
4. ¿La columna saldo del CSV se usa para algo o solo se ignora al importar?
5. ¿La app debe mostrar solo el mes actual o permitir cambiar de mes para ver resúmenes pasados?

---

## Resumen
El SPEC define una app de finanzas personales para una sola persona desde su computador, sin usuarios ni contraseñas. Tiene tres historias: registrar movimientos (manual o por CSV), ver el resumen del mes con regla 50/30/20 y semáforo, y ver el colchón de emergencia. Los datos se guardan en SQLite (datos.db) con tabla movimientos. Los criterios de aceptación reflejan las reglas de NEGOCIO.md (monto positivo, no duplicados, porcentajes 50/30/20, colchón 3-6 meses). Se dejan 5 preguntas abiertas para el equipo humano antes de continuar con el plan.