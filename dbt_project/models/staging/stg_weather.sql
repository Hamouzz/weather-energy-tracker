-- Staging : on "déplie" le JSON brut en lignes typées, une ligne = une heure
with source as (
    select
        id as raw_id,
        location,
        ingested_at,
        payload
    from {{ source('raw', 'raw_weather') }}
),

unnested as (
    select
        raw_id,
        location,
        ingested_at,
        jsonb_array_elements_text(payload -> 'hourly' -> 'time') as ts_raw,
        jsonb_array_elements_text(payload -> 'hourly' -> 'temperature_2m') as temperature_raw,
        jsonb_array_elements_text(payload -> 'hourly' -> 'precipitation') as precipitation_raw,
        jsonb_array_elements_text(payload -> 'hourly' -> 'relative_humidity_2m') as humidity_raw,
        jsonb_array_elements_text(payload -> 'hourly' -> 'wind_speed_10m') as wind_speed_raw
    from source
),

-- jsonb_array_elements_text sur plusieurs colonnes en parallèle nécessite
-- WITH ORDINALITY pour garder l'alignement des index. On refait proprement :
aligned as (
    select
        s.raw_id,
        s.location,
        s.ingested_at,
        t.ts_raw,
        t.idx,
        temp.temperature_raw,
        precip.precipitation_raw,
        hum.humidity_raw,
        wind.wind_speed_raw
    from source s
    cross join lateral jsonb_array_elements_text(s.payload -> 'hourly' -> 'time') with ordinality as t(ts_raw, idx)
    cross join lateral jsonb_array_elements_text(s.payload -> 'hourly' -> 'temperature_2m') with ordinality as temp(temperature_raw, idx2)
    cross join lateral jsonb_array_elements_text(s.payload -> 'hourly' -> 'precipitation') with ordinality as precip(precipitation_raw, idx3)
    cross join lateral jsonb_array_elements_text(s.payload -> 'hourly' -> 'relative_humidity_2m') with ordinality as hum(humidity_raw, idx4)
    cross join lateral jsonb_array_elements_text(s.payload -> 'hourly' -> 'wind_speed_10m') with ordinality as wind(wind_speed_raw, idx5)
    where t.idx = temp.idx2 and t.idx = precip.idx3 and t.idx = hum.idx4 and t.idx = wind.idx5
)

select
    {{ dbt_utils.generate_surrogate_key(['raw_id', 'ts_raw']) }} as weather_hour_id,
    raw_id,
    location,
    ingested_at,
    ts_raw::timestamp as observed_at,
    temperature_raw::numeric as temperature_c,
    precipitation_raw::numeric as precipitation_mm,
    humidity_raw::numeric as humidity_pct,
    wind_speed_raw::numeric as wind_speed_kmh
from aligned