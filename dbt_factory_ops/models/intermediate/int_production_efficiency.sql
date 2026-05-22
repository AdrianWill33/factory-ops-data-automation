SELECT
    p.order_id,
    p.product_id,
    p.production_line,
    p.planned_qty,
    p.actual_qty,
    CAST(p.actual_qty AS DECIMAL(18, 4)) / NULLIF(p.planned_qty, 0) AS achievement_rate,
    p.planned_finish_date,
    p.actual_finish_date,
    CASE WHEN p.actual_finish_date > p.planned_finish_date THEN 1 ELSE 0 END AS is_delayed,
    q.inspection_qty,
    q.defect_qty,
    1 - CAST(q.defect_qty AS DECIMAL(18, 4)) / NULLIF(q.inspection_qty, 0) AS yield_rate
FROM {{ ref('stg_production_orders') }} AS p
LEFT JOIN {{ ref('stg_quality_records') }} AS q
    ON p.order_id = q.order_id
    AND p.product_id = q.product_id
