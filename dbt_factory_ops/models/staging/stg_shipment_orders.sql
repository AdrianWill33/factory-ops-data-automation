SELECT
    shipment_id,
    customer,
    product_id,
    CAST(shipment_qty AS INT) AS shipment_qty,
    CAST(planned_ship_date AS DATE) AS planned_ship_date,
    CAST(actual_ship_date AS DATE) AS actual_ship_date,
    status
FROM {{ source('raw', 'shipment_orders') }}
