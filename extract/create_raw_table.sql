CREATE TABLE IF NOT EXISTS raw_weather (
    id SERIAL PRIMARY KEY,
    location VARCHAR(100) NOT NULL,
    ingested_at TIMESTAMP NOT NULL,
    source VARCHAR(50) NOT NULL,
    payload JSONB NOT NULL,
    loaded_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_raw_weather_ingested_at ON raw_weather (ingested_at);