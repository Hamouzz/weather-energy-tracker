select
    region,
    date_trunc('day', observed_at) as observation_date,
    round(avg(consumption_mw), 2) as avg_consumption_mw,
    round(max(consumption_mw), 2) as peak_consumption_mw,
    round(avg(nuclear_mw), 2) as avg_nuclear_mw,
    round(avg(wind_mw), 2) as avg_wind_mw,
    round(avg(solar_mw), 2) as avg_solar_mw,
    round(avg(hydro_mw), 2) as avg_hydro_mw,
    round(
        avg(wind_mw + solar_mw + hydro_mw + bioenergy_mw)
        / nullif(avg(consumption_mw), 0) * 100,
    2) as renewable_share_pct,
    count(*) as nb_observations
from {{ ref('stg_energy') }}
group by region, date_trunc('day', observed_at)