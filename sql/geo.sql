CREATE EXTENSION IF NOT EXISTS postgis;

-- Turn lat/lon numbers into proper geographic points
DROP TABLE IF EXISTS warehouse.dim_mrt_station;
CREATE TABLE warehouse.dim_mrt_station AS
SELECT station_name, station_code, line,
       ST_SetSRID(ST_MakePoint(lon, lat), 4326) AS geom
FROM staging.mrt_coords
WHERE lat IS NOT NULL;

DROP TABLE IF EXISTS warehouse.dim_block;
CREATE TABLE warehouse.dim_block AS
SELECT town, block, street_name,
       ST_SetSRID(ST_MakePoint(lon, lat), 4326) AS geom
FROM staging.block_coords
WHERE lat IS NOT NULL;

CREATE INDEX ON warehouse.dim_mrt_station USING GIST (geom);

-- For each block, find the nearest station and its distance in metres
DROP TABLE IF EXISTS mart.block_nearest_mrt;
CREATE TABLE mart.block_nearest_mrt AS
SELECT b.town, b.block, b.street_name,
       s.station_name AS nearest_mrt,
       ROUND(ST_Distance(b.geom::geography, s.geom::geography)::numeric) AS distance_m
FROM warehouse.dim_block b
CROSS JOIN LATERAL (
    SELECT station_name, geom
    FROM warehouse.dim_mrt_station
    ORDER BY b.geom <-> geom
    LIMIT 1
) s;