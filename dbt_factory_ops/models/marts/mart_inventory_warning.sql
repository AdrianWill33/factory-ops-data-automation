SELECT
    material_id,
    material_name,
    warehouse,
    current_stock,
    safety_stock,
    stock_gap,
    risk_level,
    updated_at
FROM {{ ref('int_inventory_risk') }}
WHERE risk_level = 'HIGH'
