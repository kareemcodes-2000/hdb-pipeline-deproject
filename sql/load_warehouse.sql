INSERT INTO warehouse.dim_town (town_name) 
SELECT DISTINCT town FROM staging.resale
ON CONFLICT (town_name) DO NOTHING; 

INSERT INTO warehouse.dim_flat_type (flat_type, flat_model)
SELECT DISTINCT flat_type, flat_model FROM staging.resale
ON CONFLICT (flat_type, flat_model) DO NOTHING;

-- FULL REFRESH OF THE FACT TABLE 
TRUNCATE warehouse.fact_resale; 

INSERT INTO warehouse.fact_resale (
    month, town_id, flat_type_id, block, street_name,
    storey_min, storey_max, floor_area_sqm, lease_commence_year,
    remaining_lease_months, resale_price, price_per_sqm
)

SELECT 
    s.month::date, t.town_id, f.flat_type_id, s.block, s.street_name,
    s.storey_min, s.storey_max, s.floor_area_sqm, s.lease_commence_date, 
    s.remaining_lease_months, s.resale_price, s.price_per_sqm
FROM staging.resale s
JOIN warehouse.dim_town t ON t.town_name = s.town
JOIN warehouse.dim_flat_type f ON f.flat_type = s.flat_type AND f.flat_model = s.flat_model;