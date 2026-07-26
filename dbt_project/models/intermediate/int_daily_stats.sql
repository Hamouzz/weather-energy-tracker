-- Agrégation journalière : température moyenne, min, max, cumul de pluie
select
    location,
    date_trunc('day', observed_at) as observation_date,
    round(avg(temperature_c), 2) as avg_temperature_c,
    round(min(temperature_c), 2) as min_temperature_c,
    round(max(temperature_c), 2) as max_temperature_c,
    round(sum(precipitation_mm), 2) as total_precipitation_mm,
    round(avg(humidity_pct), 2) as avg_humidity_pct,
    round(avg(wind_speed_kmh), 2) as avg_wind_speed_kmh,
    count(*) as nb_observations
from {{ ref('stg_weather') }}
group by location, date_trunc('day', observed_at)