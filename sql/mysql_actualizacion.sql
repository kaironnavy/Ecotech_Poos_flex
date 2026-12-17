-- EcoTech - Actualización de una BD MySQL creada con la versión anterior.
-- crear_bd.py la aplica sola si la tabla proyecto todavía no tiene la columna estado.
-- Las tablas nuevas (asignacion, registro_horas) las crea mysql_esquema.sql.
-- Los proyectos que ya existían quedan ACTIVO por el valor por defecto.

ALTER TABLE proyecto
    ADD COLUMN estado VARCHAR(10) NOT NULL DEFAULT 'ACTIVO',
    ADD COLUMN cerrado_por INT NULL,
    ADD COLUMN fecha_cierre DATETIME NULL,
    ADD CONSTRAINT chk_proyecto_estado CHECK (estado IN ('ACTIVO', 'CERRADO')),
    ADD CONSTRAINT chk_proyecto_cierre CHECK (estado = 'ACTIVO' OR (cerrado_por IS NOT NULL AND fecha_cierre IS NOT NULL)),
    ADD CONSTRAINT fk_proyecto_cerrado_por FOREIGN KEY (cerrado_por) REFERENCES usuario(id);
