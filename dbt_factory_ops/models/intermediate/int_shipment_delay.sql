SELECT
    shipment_id,
    customer,
    product_id,
    shipment_qty,
    planned_ship_date,
    actual_ship_date,
    DATEDIFF(day, planned_ship_date, actual_ship_date) AS delay_days,
    status
FROM {{ ref('stg_shipment_orders') }}
WHERE actual_ship_date > planned_ship_date
