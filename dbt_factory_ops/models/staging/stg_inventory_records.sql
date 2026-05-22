SELECT
    material_id,
    material_name,
    warehouse,
    CAST(current_stock AS INT) AS current_stock,
    CAST(safety_stock AS INT) AS safety_stock,
    CAST(updated_at AS DATETIME2) AS updated_at
FROM {{ source('raw', 'inventory_records') }}
