CREATE SCHEMA IF NOT EXISTS mart; 

DROP TABLE IF EXISTS mart.monthly_town_prices;

CREATE TABLE mart.monthly_town_prices AS 
WITH monthly AS (
    SELECT t.town_name AS town,
    ft.flat_type,
    f.month,
    COUNT(*) AS sales, 
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.resale_price) AS median_price, 
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.price_per_sqm) AS median_psm
    FROM warehouse.fact_resale f 
    JOIN warehouse.dim_town t USING (town_id) 
    JOIN warehouse.dim_flat_type ft USING (flat_type_id)
    GROUP BY t.town_name, ft.flat_type, f.month
)
SELECT
town, 
flat_type, 
month,
sales, 
ROUND(median_price::numeric) AS median_price, 
ROUND(median_psm::numeric, 2) AS median_psm, 
CASE WHEN LAG(month) OVER w = month - INTERVAL '1 month' 
THEN ROUND(((median_price / LAG(median_price) OVER w)-1)::numeric*100, 1) END AS mom_change_pct,
ROUND(AVG(median_price) OVER (w ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)::numeric) AS rolling_3m_price
FROM monthly
WINDOW w AS (PARTITION BY town, flat_type ORDER BY month);

CREATE INDEX ON mart.monthly_town_prices (town, flat_type, month); 