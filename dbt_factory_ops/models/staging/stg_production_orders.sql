SELECT
    order_id,
    product_id,
    CAST(planned_qty AS INT) AS planned_qty,
    CAST(actual_qty AS INT) AS actual_qty,
    CAST(planned_start_date AS DATE) AS planned_start_date,
    CAST(planned_finish_date AS DATE) AS planned_finish_date,
    CAST(actual_finish_date AS DATE) AS actual_finish_date,
    production_line,
    status
FROM {{ source('raw', 'production_orders') }}
