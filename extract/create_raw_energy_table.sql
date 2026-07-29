CREATE TABLE IF NOT EXISTS raw_energy (
    id SERIAL PRIMARY KEY,
    region VARCHAR(100) NOT NULL,
    ingested_at TIMESTAMP NOT NULL,
    source VARCHAR(50) NOT NULL,
    payload JSONB NOT NULL,
    loaded_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_raw_energy_ingested_at ON raw_energy (ingested_at);