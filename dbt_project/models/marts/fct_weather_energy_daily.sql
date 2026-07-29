-- Table de faits combinée météo + énergie, grain journalier
-- Jointure sur la date (la région Auvergne-Rhône-Alpes contient Annecy)

with weather as (
    select * from {{ ref('fct_weather_daily') }}
),

energy as (
    select * from {{ ref('int_daily_energy_stats') }}
),

joined as (
    select
        {{ dbt_utils.generate_surrogate_key(['weather.location', 'weather.observation_date']) }} as weather_energy_day_key,
        weather.location,
        energy.region,
        weather.observation_date,

        -- Météo
        weather.avg_temperature_c,
        weather.min_temperature_c,
        weather.max_temperature_c,
        weather.total_precipitation_mm,
        weather.avg_humidity_pct,
        weather.avg_wind_speed_kmh,
        weather.temperature_category,
        weather.has_rain,

        -- Énergie
        energy.avg_consumption_mw,
        energy.peak_consumption_mw,
        energy.avg_nuclear_mw,
        energy.avg_wind_mw,
        energy.avg_solar_mw,
        energy.avg_hydro_mw,
        energy.renewable_share_pct

    from weather
    left join energy
        on weather.observation_date = energy.observation_date
)

select * from joined