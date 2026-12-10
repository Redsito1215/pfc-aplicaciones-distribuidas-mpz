CREATE TABLE IF NOT EXISTS solicitud (
    id UUID PRIMARY KEY,
    propietario TEXT NOT NULL,
    titulo VARCHAR(200) NOT NULL,
    descripcion VARCHAR(2000) NOT NULL
);
