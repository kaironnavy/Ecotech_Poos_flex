-- EcoTech - Actualización de una BD SQLite creada con la versión anterior.
-- crear_bd.py la aplica sola si la tabla proyecto todavía no tiene la columna estado.
-- Las tablas nuevas (asignacion, registro_horas) las crea sqlite_esquema.sql.
-- Los proyectos que ya existían quedan ACTIVO por el valor por defecto.

ALTER TABLE proyecto ADD COLUMN estado TEXT NOT NULL DEFAULT 'ACTIVO'
    CHECK (estado IN ('ACTIVO', 'CERRADO'));

ALTER TABLE proyecto ADD COLUMN cerrado_por INTEGER NULL REFERENCES usuario(id)
    CHECK (estado = 'ACTIVO' OR cerrado_por IS NOT NULL);

ALTER TABLE proyecto ADD COLUMN fecha_cierre TEXT NULL
    CHECK (estado = 'ACTIVO' OR fecha_cierre IS NOT NULL);
