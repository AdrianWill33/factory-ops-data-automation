SELECT
    order_id,
    material_id,
    planned_usage,
    actual_usage,
    actual_usage - planned_usage AS overuse_qty,
    actual_usage / NULLIF(planned_usage, 0) - 1 AS overuse_rate
FROM {{ ref('stg_material_consumption') }}
WHERE actual_usage > planned_usage
