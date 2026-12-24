CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS warehouse;

CREATE TABLE IF NOT EXISTS warehouse.dim_town (
    town_id SERIAL PRIMARY KEY,
    town_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS warehouse.dim_flat_type ( 
    flat_type_id SERIAL PRIMARY KEY,
    flat_type TEXT NOT NULL,
    flat_model TEXT NOT NULL,
    UNIQUE (flat_type, flat_model)
);

CREATE TABLE IF NOT EXISTS warehouse.fact_resale (
    resale_id               BIGSERIAL PRIMARY KEY, 
    month                   DATE NOT NULL,
    town_id                 INT NOT NULL REFERENCES warehouse.dim_town,
    flat_type_id            INT NOT NULL REFERENCES warehouse.dim_flat_type,
    block                   TEXT, 
    street_name             TEXT,
    storey_min              INT,
    storey_max              INT,
    floor_area_sqm          NUMERIC,
    lease_commence_year     INT, 
    remaining_lease_months  INT, 
    resale_price            NUMERIC,
    price_per_sqm           NUMERIC
);