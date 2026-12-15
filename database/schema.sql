
CREATE TABLE IF NOT EXISTS countries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,

    lamin DOUBLE PRECISION NOT NULL,
    lamax DOUBLE PRECISION NOT NULL,
    lomin DOUBLE PRECISION NOT NULL,
    lomax DOUBLE PRECISION NOT NULL,

    CONSTRAINT valid_latitude
        CHECK (lamin <= lamax),

    CONSTRAINT valid_longitude
        CHECK (lomin <= lomax)
);


CREATE TABLE IF NOT EXISTS aeroplanes (
    id SERIAL PRIMARY KEY,

    icao24 VARCHAR(6) NOT NULL,
    callsign VARCHAR(20),
    origin_country VARCHAR(100) NOT NULL,

    baro_altitude DOUBLE PRECISION,
    velocity DOUBLE PRECISION,
    vertical_rate DOUBLE PRECISION,

    country_id INTEGER NOT NULL,

    CONSTRAINT fk_country
        FOREIGN KEY (country_id)
        REFERENCES countries(id)
        ON DELETE CASCADE,

    CONSTRAINT unique_aeroplane_per_country
        UNIQUE (country_id, icao24),

    CONSTRAINT valid_velocity
        CHECK (velocity IS NULL OR velocity >= 0)
);


CREATE INDEX IF NOT EXISTS idx_aeroplanes_country_id
    ON aeroplanes(country_id);

CREATE INDEX IF NOT EXISTS idx_aeroplanes_callsign
    ON aeroplanes(callsign);
