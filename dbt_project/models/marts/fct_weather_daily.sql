-- Table de faits journalière, prête pour la BI
-- Grain : une ligne par jour et par localisation

with daily as (
    select * from {{ ref('int_daily_stats') }}
),

enriched as (
    select
        {{ dbt_utils.generate_surrogate_key(['location', 'observation_date']) }} as weather_day_key,
        location,
        observation_date,
        avg_temperature_c,
        min_temperature_c,
        max_temperature_c,
        total_precipitation_mm,
        avg_humidity_pct,
        avg_wind_speed_kmh,
        nb_observations,
        case
            when avg_temperature_c >= 25 then 'chaud'
            when avg_temperature_c <= 5 then 'froid'
            else 'tempéré'
        end as temperature_category,
        case when total_precipitation_mm > 0 then true else false end as has_rain
    from daily
)

select * from enriched