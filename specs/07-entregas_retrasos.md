# 07 · Dataset `entregas_retrasos.csv`

Consulta: [`../queries/entregas_retrasos.sql`](../queries/entregas_retrasos.sql)

## Objetivo

Analizar los **tiempos de entrega y los retrasos**: cuánto tarda cada pedido y si llegó a tiempo.

## Grano

- **Una fila = un pedido.**
- Clave del grano: `order_id`.
- Fuente: `orders`, `order_payments` agregada por pedido y `customers` para el estado brasileño.

## Columnas y tipos

Contrato completo (columna, tipo, nulabilidad y origen): [`08-contrato-csv.md`](08-contrato-csv.md#4-entregas_retrasoscsv).

Clave del grano: `order_id`. Columnas: `order_id`, `estado`, `order_status`, `total_pagado`,
`fecha_compra`, `fecha_entrega`, `fecha_estimada`, `dias_entrega`, `dias_retraso`, `con_retraso`.

## KPIs

Tiempo de entrega (días), días de retraso, % de entregas con retraso, % a tiempo.

## Validaciones de grano

- [ ] `order_id` sin nulos.
- [ ] `order_id` único (sin duplicados).
- [ ] Pedidos sin fecha de entrega (aún no entregados) tratados explícitamente.

## Notas

- `orders` ya está a grano pedido: **no** unir con `order_items` ni `order_reviews` en el mismo
  dataset sin agregar antes.
- Conservar todos los pedidos para el KPI «Pedidos realizados», incluidos los cancelados.
  Unir los pagos agregados mediante `LEFT JOIN` para conservar también los pedidos sin pagos.
- Los pedidos no entregados se incluyen con `dias_entrega`, `dias_retraso` y `con_retraso` nulos
  (decisión en [`01-grano-kpis.md`](01-grano-kpis.md)).
