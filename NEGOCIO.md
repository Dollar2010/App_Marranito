# NEGOCIO.md

## 1. Especialidad y problema
Asesor de finanzas personales para personas en Colombia que viven de su sueldo. El problema es que no saben en qué se les va la plata ni si están ahorrando lo suficiente, porque lo llevan en la cabeza o en notas del celular.

## 2. Vocabulario
- **Ingresos**: plata que entra el mes, por ejemplo el sueldo de $2.500.000 COP.
- **Gastos esenciales**: arriendo, mercado, servicios públicos y transporte; son necesarios para vivir.
- **Disfrute**: salidas, gustos, suscripciones y cosas que no son necesarias pero se quieren tener.
- **Ahorro**: dinero que se aparta y no se gasta el mes actual.
- **Colchón o fondo de emergencia**: ahorro de entre 3 y 6 meses de gastos esenciales, para usarse solo en emergencias.
- **Inversión en renta fija**: dinero colocado en un producto con rendimiento fijo, por ejemplo un CDT.
- **Inversión en renta variable**: dinero colocado en productos cuyo rendimiento varía, por ejemplo acciones o fondos de inversión.
- **Imprevistos**: gastos que no estaban en el plan, como una reparación del hogar o una consulta médica no programada.

## 3. Reglas del negocio
1. Cada movimiento debe tener fecha, categoría (ingreso, gasto esencial, disfrute, ahorro o imprevisto), monto y descripción.
2. Los ingresos del mes se distribuyen con la regla 50/30/20: esenciales hasta 50 %, disfrute hasta 30 %, y ahorro e inversión al menos 20 %.
3. El colchón de emergencia debe cubrir entre 3 y 6 meses de los gastos esenciales del mes.
4. No se permite registrar un movimiento con monto negativo o cero.
5. Cada movimiento debe asignarse a un mes específico y no se puede duplicar con la misma fecha, categoría y monto exacto.
6. El ahorro mensual no puede superar el monto de ingresos menos gastos esenciales y disfrute del mes.
7. La app no maneja plata real, no hace transacciones bancarias y no da recomendaciones de inversión.
8. Los cálculos del mes se hacen solo con movimientos de ese mes; los meses anteriores no se modifican al registrar nuevos movimientos.

## 4. Cálculos
- **Total de ingresos del mes**: suma de todos los movimientos de tipo ingreso del mes.
  - Ejemplo: sueldo $2.500.000 + bono $300.000 = $2.800.000 COP.
- **Total de gastos esenciales del mes**: suma de movimientos de categoría esenciales.
  - Ejemplo: arriendo $900.000 + mercado $400.000 + servicios $150.000 + transporte $120.000 = $1.570.000 COP.
- **Total de disfrute del mes**: suma de movimientos de categoría disfrute.
  - Ejemplo: restaurantes $200.000 + suscripciones $50.000 = $250.000 COP.
- **Total de ahorro e inversión del mes**: suma de movimientos de categoría ahorro.
  - Ejemplo: ahorro $400.000 + CDT $500.000 = $900.000 COP.
- **Porcentaje esenciales sobre ingresos**: (esenciales / ingresos) × 100. Debe ser ≤ 50 %.
  - Ejemplo: ($1.570.000 / $2.800.000) × 100 = 56 %. Supera el 50 %: está por encima de lo recomendado.
- **Porcentaje disfrute sobre ingresos**: (disfrute / ingresos) × 100. Debe ser ≤ 30 %.
  - Ejemplo: ($250.000 / $2.800.000) × 100 = 8.9 %. Está dentro del límite.
- **Porcentaje ahorro e inversión sobre ingresos**: (ahorro + inversión / ingresos) × 100. Debe ser ≥ 20 %.
  - Ejemplo: ($900.000 / $2.800.000) × 100 = 32.1 %. Cumple el mínimo del 20 %.
- **Saldo del mes**: ingresos - (esenciales + disfrute + ahorro + imprevistos).
  - Ejemplo: $2.800.000 - ($1.570.000 + $250.000 + $900.000 + $0) = $80.000 COP sobrantes.
- **Meta de colchón de emergencia**: gastos esenciales del mes × 3 a × 6.
  - Ejemplo: $1.570.000 × 3 = $4.710.000 COP como mínimo recomendado.

## 5. Errores típicos
- Registrar solo los gastos grandes y olvidar los gastos pequeños del día a día, que al mes suman mucho.
- No diferenciar esenciales de disfrute, pensando que todo lo que se gasta es necesario.
- No apartar ahorro primero y gastar lo que sobra, que suele ser nada.
- Mezclar el colchón de emergencia con el ahorro para viajes o gustos.
- Registrar un ingreso como gasto o viceversa, lo que descuadra el saldo del mes.
- No revisar el mes cerrado y seguir gastando sin saber si se pasó del presupuesto.

## 6. Lo mínimo útil
1. Registrar un ingreso o gasto con categoría, monto y fecha.
2. Ver el resumen del mes con los totales por categoría y los porcentajes de la regla 50/30/20.

## 7. Fuera de la versión 1
- Conectar con bancos o importar extractos bancarios automáticamente.
- Metas de ahorro personalizadas (viaje, casa, carro).
- Gráficos avanzados o comparativos de varios meses.
- Recordatorios por correo o WhatsApp.
- Recomendaciones de inversión o asesoría automatizada.

---

## Resumen
El asesor ayuda a personas en Colombia que viven de su sueldo a ordenar su plata registrando ingresos y gastos por categoría. La app usa la regla 50/30/20: esenciales hasta 50 %, disfrute hasta 30 %, ahorro e inversión al menos 20 %. Los cálculos clave son totales por categoría, porcentajes sobre ingresos, saldo del mes y meta del colchón de emergencia. Lo mínimo útil es registrar movimientos y ver el resumen mensual. Todo es en pesos colombianos, sin IA y sin manejar plata real.