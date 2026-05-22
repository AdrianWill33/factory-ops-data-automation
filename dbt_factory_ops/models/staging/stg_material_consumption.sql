SELECT
    order_id,
    material_id,
    CAST(planned_usage AS DECIMAL(18, 2)) AS planned_usage,
    CAST(actual_usage AS DECIMAL(18, 2)) AS actual_usage
FROM {{ source('raw', 'material_consumption') }}
