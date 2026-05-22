SELECT
    order_id,
    product_id,
    CAST(inspection_qty AS INT) AS inspection_qty,
    CAST(defect_qty AS INT) AS defect_qty,
    defect_reason
FROM {{ source('raw', 'quality_records') }}
