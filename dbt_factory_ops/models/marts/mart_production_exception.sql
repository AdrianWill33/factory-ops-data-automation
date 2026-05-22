SELECT
    order_id,
    product_id,
    production_line,
    planned_qty,
    actual_qty,
    achievement_rate,
    planned_finish_date,
    actual_finish_date,
    is_delayed,
    inspection_qty,
    defect_qty,
    yield_rate
FROM {{ ref('int_production_efficiency') }}
WHERE is_delayed = 1
    OR achievement_rate < 0.95
    OR yield_rate < 0.97
