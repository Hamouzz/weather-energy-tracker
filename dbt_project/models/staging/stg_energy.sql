-- Staging : une ligne par relevé quart-horaire, typée et nettoyée
with source as (
    select
        id as raw_id,
        region,
        ingested_at,
        payload
    from {{ source('raw', 'raw_energy') }}
),

unnested as (
    select
        raw_id,
        region,
        ingested_at,
        jsonb_array_elements(payload -> 'results') as record
    from source
)

select
    {{ dbt_utils.generate_surrogate_key(['raw_id', "record->>'date_heure'"]) }} as energy_record_id,
    raw_id,
    region,
    ingested_at,
    (record->>'date_heure')::timestamptz as observed_at,
    (record->>'consommation')::numeric as consumption_mw,
    (record->>'thermique')::numeric as thermal_mw,
    (record->>'nucleaire')::numeric as nuclear_mw,
    (record->>'eolien')::numeric as wind_mw,
    (record->>'solaire')::numeric as solar_mw,
    (record->>'hydraulique')::numeric as hydro_mw,
    (record->>'bioenergies')::numeric as bioenergy_mw,
    (record->>'ech_physiques')::numeric as physical_exchanges_mw
from unnested