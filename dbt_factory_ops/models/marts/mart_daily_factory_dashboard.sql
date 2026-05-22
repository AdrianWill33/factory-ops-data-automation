SELECT
    actual_finish_date AS production_date,
    SUM(planned_qty) AS total_planned_qty,
    SUM(actual_qty) AS total_actual_qty,
    CAST(SUM(actual_qty) AS DECIMAL(18, 4)) / NULLIF(SUM(planned_qty), 0) AS daily_achievement_rate,
    SUM(is_delayed) AS delayed_orders,
    COUNT(*) AS order_count
FROM {{ ref('int_production_efficiency') }}
GROUP BY actual_finish_date
