-- EcoTech - Esquema completo para SQLite
-- Lo ejecuta src/persistencia/crear_bd.py cuando DB_ENGINE=sqlite.
-- Tablas de la versión base: departamento, empleado, usuario, proyecto, indicador.
-- Nuevas en esta versión: columnas de estado en proyecto, asignacion y registro_horas.
-- SQLite exige "PRAGMA foreign_keys = ON" en cada conexión (lo hace conexion.py).

CREATE TABLE IF NOT EXISTS departamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS empleado (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    correo TEXT NOT NULL UNIQUE,
    direccion TEXT NOT NULL,
    salario REAL NOT NULL,
    fecha_contrato TEXT NOT NULL,
    departamento_id INTEGER NULL,
    FOREIGN KEY (departamento_id) REFERENCES departamento(id)
);

CREATE TABLE IF NOT EXISTS usuario (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_usuario TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    empleado_id INTEGER NOT NULL UNIQUE,
    rol TEXT NOT NULL DEFAULT 'empleado',
    FOREIGN KEY (empleado_id) REFERENCES empleado(id)
);

CREATE TABLE IF NOT EXISTS proyecto (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'ACTIVO' CHECK (estado IN ('ACTIVO', 'CERRADO')),
    cerrado_por INTEGER NULL REFERENCES usuario(id),
    fecha_cierre TEXT NULL,
    -- Un proyecto cerrado siempre tiene responsable y fecha de cierre
    CHECK (estado = 'ACTIVO' OR (cerrado_por IS NOT NULL AND fecha_cierre IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS indicador (
    codigo VARCHAR(10) NOT NULL,
    fecha CHAR(10) NOT NULL,
    valor DOUBLE NOT NULL,
    PRIMARY KEY (codigo, fecha)
);

-- Qué empleados trabajan en cada proyecto (relación muchos a muchos)
CREATE TABLE IF NOT EXISTS asignacion (
    empleado_id INTEGER NOT NULL REFERENCES empleado(id),
    proyecto_id INTEGER NOT NULL REFERENCES proyecto(id),
    PRIMARY KEY (empleado_id, proyecto_id)
);

-- Horas registradas por los empleados y su revisión
CREATE TABLE IF NOT EXISTS registro_horas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    empleado_id INTEGER NOT NULL,
    proyecto_id INTEGER NOT NULL,
    fecha TEXT NOT NULL,
    horas REAL NOT NULL CHECK (horas > 0 AND horas <= 24),
    descripcion TEXT NOT NULL DEFAULT '',
    estado TEXT NOT NULL DEFAULT 'PENDIENTE' CHECK (estado IN ('PENDIENTE', 'APROBADO', 'RECHAZADO')),
    ultima_decision TEXT NULL CHECK (ultima_decision IN ('APROBADO', 'RECHAZADO')),
    motivo_rechazo TEXT NULL,
    revisado_por INTEGER NULL REFERENCES usuario(id),
    fecha_decision TEXT NULL,
    -- Solo se registran horas en proyectos donde el empleado está asignado
    FOREIGN KEY (empleado_id, proyecto_id) REFERENCES asignacion(empleado_id, proyecto_id),
    -- Toda decisión tiene responsable y fecha; un rechazo siempre tiene motivo
    CHECK (ultima_decision IS NULL OR (revisado_por IS NOT NULL AND fecha_decision IS NOT NULL)),
    CHECK (ultima_decision IS NULL OR ultima_decision <> 'RECHAZADO' OR motivo_rechazo IS NOT NULL),
    -- El estado actual es PENDIENTE o coincide con la última decisión
    CHECK (estado = 'PENDIENTE' OR estado = ultima_decision)
);

-- Índice para buscar rápido los registros por proyecto y estado
CREATE INDEX IF NOT EXISTS idx_registro_proyecto_estado ON registro_horas (proyecto_id, estado);
