# 04 · Dataset `clientes_actividad.csv`

Consulta: [`../queries/clientes_actividad.sql`](../queries/clientes_actividad.sql)

## Objetivo

Analizar el **comportamiento de clientes y patrones de compra**: cuánto compra cada persona,
con qué frecuencia y cuánto gasta.

## Grano

- **Una fila = un cliente único.**
- Clave del grano: `customer_unique_id` (la persona real; `customer_id` es por pedido).
- Fuentes: `orders`, `customers`, `order_payments`.

## Columnas y tipos

Contrato completo (columna, tipo, nulabilidad y origen): [`08-contrato-csv.md`](08-contrato-csv.md#1-clientes_actividadcsv).

Clave del grano: `customer_unique_id`. Columnas: `customer_unique_id`, `pedidos`, `gasto_total`,
`ticket_medio`, `primera_compra`, `ultima_compra`, `recencia_dias`, `estado`, `ciudad`.

## KPIs

Nº de clientes, pedidos por cliente, ticket medio, gasto total, recencia.

## Validaciones de grano

- [ ] `customer_unique_id` sin nulos.
- [ ] `customer_unique_id` único (sin duplicados).
- [ ] `gasto_total` agregado es coherente con `order_payments`.

## Notas

- Para no inflar el gasto, agregar pagos **antes** de unir con clientes (por pedido).
- La geografía sale de `customers`, pero un cliente puede tener varios pedidos con ciudad/estado
  distintos: se toma la del pedido más reciente (ver [`01-grano-kpis.md`](01-grano-kpis.md)).
