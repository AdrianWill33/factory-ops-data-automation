SELECT
    material_id,
    material_name,
    warehouse,
    current_stock,
    safety_stock,
    current_stock - safety_stock AS stock_gap,
    CASE
        WHEN current_stock < safety_stock THEN 'HIGH'
        ELSE 'NORMAL'
    END AS risk_level,
    updated_at
FROM {{ ref('stg_inventory_records') }}
