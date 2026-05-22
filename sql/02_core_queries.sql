-- 1. 库存低于安全库存的物料
SELECT
    material_id,
    material_name,
    warehouse,
    current_stock,
    safety_stock,
    current_stock - safety_stock AS stock_gap
FROM dbo.inventory_records
WHERE current_stock < safety_stock
ORDER BY stock_gap ASC;

-- 2. 延期完成的生产工单
SELECT
    order_id,
    product_id,
    planned_finish_date,
    actual_finish_date,
    DATEDIFF(day, planned_finish_date, actual_finish_date) AS delay_days
FROM dbo.production_orders
WHERE actual_finish_date > planned_finish_date
ORDER BY delay_days DESC;

-- 3. 生产达成率低于 95% 的工单
SELECT
    order_id,
    product_id,
    planned_qty,
    actual_qty,
    CAST(actual_qty AS DECIMAL(18, 4)) / NULLIF(planned_qty, 0) AS achievement_rate
FROM dbo.production_orders
WHERE CAST(actual_qty AS DECIMAL(18, 4)) / NULLIF(planned_qty, 0) < 0.95
ORDER BY achievement_rate ASC;

-- 4. 实际用料超过计划用料的物料记录
SELECT
    order_id,
    material_id,
    planned_usage,
    actual_usage,
    actual_usage - planned_usage AS overuse_qty,
    actual_usage / NULLIF(planned_usage, 0) - 1 AS overuse_rate
FROM dbo.material_consumption
WHERE actual_usage > planned_usage
ORDER BY overuse_rate DESC;

-- 5. 发货延期订单
SELECT
    shipment_id,
    customer,
    product_id,
    planned_ship_date,
    actual_ship_date,
    DATEDIFF(day, planned_ship_date, actual_ship_date) AS delay_days
FROM dbo.shipment_orders
WHERE actual_ship_date > planned_ship_date
ORDER BY delay_days DESC;

-- 6. 每日产量汇总
SELECT
    actual_finish_date AS production_date,
    SUM(planned_qty) AS total_planned_qty,
    SUM(actual_qty) AS total_actual_qty,
    COUNT(*) AS order_count,
    SUM(CASE WHEN actual_finish_date > planned_finish_date THEN 1 ELSE 0 END) AS delayed_orders
FROM dbo.production_orders
GROUP BY actual_finish_date
ORDER BY actual_finish_date;
