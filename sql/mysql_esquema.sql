-- EcoTech - Esquema completo para MySQL 8.0.16+ / MariaDB 10.4+
-- Antes: CREATE DATABASE ecotech CHARACTER SET utf8mb4;  (nombre = DB_NAME del .env)
-- Lo ejecuta src/persistencia/crear_bd.py cuando DB_ENGINE=mysql.
-- El orden importa: cada tabla se crea después de las tablas a las que apunta.

CREATE TABLE IF NOT EXISTS departamento (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS empleado (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(150) NOT NULL UNIQUE,
    direccion VARCHAR(150) NOT NULL,
    salario DECIMAL(10, 2) NOT NULL,
    fecha_contrato DATE NOT NULL,
    departamento_id INT NULL,
    FOREIGN KEY (departamento_id) REFERENCES departamento(id)
);

CREATE TABLE IF NOT EXISTS usuario (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    empleado_id INT NOT NULL UNIQUE,
    rol VARCHAR(20) NOT NULL DEFAULT 'empleado',
    FOREIGN KEY (empleado_id) REFERENCES empleado(id)
);

CREATE TABLE IF NOT EXISTS proyecto (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    estado VARCHAR(10) NOT NULL DEFAULT 'ACTIVO',
    cerrado_por INT NULL,
    fecha_cierre DATETIME NULL,
    CONSTRAINT chk_proyecto_estado CHECK (estado IN ('ACTIVO', 'CERRADO')),
    -- Un proyecto cerrado siempre tiene responsable y fecha de cierre
    CONSTRAINT chk_proyecto_cierre CHECK (estado = 'ACTIVO' OR (cerrado_por IS NOT NULL AND fecha_cierre IS NOT NULL)),
    CONSTRAINT fk_proyecto_cerrado_por FOREIGN KEY (cerrado_por) REFERENCES usuario(id)
);

CREATE TABLE IF NOT EXISTS indicador (
    codigo VARCHAR(10) NOT NULL,
    fecha CHAR(10) NOT NULL,
    valor DOUBLE NOT NULL,
    PRIMARY KEY (codigo, fecha)
);

-- Qué empleados trabajan en cada proyecto (relación muchos a muchos)
CREATE TABLE IF NOT EXISTS asignacion (
    empleado_id INT NOT NULL,
    proyecto_id INT NOT NULL,
    PRIMARY KEY (empleado_id, proyecto_id),
    CONSTRAINT fk_asignacion_empleado FOREIGN KEY (empleado_id) REFERENCES empleado(id),
    CONSTRAINT fk_asignacion_proyecto FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
);

-- Horas registradas por los empleados y su revisión
CREATE TABLE IF NOT EXISTS registro_horas (
    id INT PRIMARY KEY AUTO_INCREMENT,
    empleado_id INT NOT NULL,
    proyecto_id INT NOT NULL,
    fecha DATE NOT NULL,
    horas DECIMAL(4, 2) NOT NULL,
    descripcion VARCHAR(255) NOT NULL DEFAULT '',
    estado VARCHAR(10) NOT NULL DEFAULT 'PENDIENTE',
    ultima_decision VARCHAR(10) NULL,
    motivo_rechazo VARCHAR(255) NULL,
    revisado_por INT NULL,
    fecha_decision DATETIME NULL,
    CONSTRAINT chk_registro_horas CHECK (horas > 0 AND horas <= 24),
    CONSTRAINT chk_registro_estado CHECK (estado IN ('PENDIENTE', 'APROBADO', 'RECHAZADO')),
    CONSTRAINT chk_registro_decision CHECK (ultima_decision IN ('APROBADO', 'RECHAZADO')),
    -- Toda decisión tiene responsable y fecha, y un rechazo siempre tiene motivo
    CONSTRAINT chk_decision_completa CHECK (ultima_decision IS NULL OR (revisado_por IS NOT NULL AND fecha_decision IS NOT NULL)),
    CONSTRAINT chk_rechazo_con_motivo CHECK (ultima_decision IS NULL OR ultima_decision <> 'RECHAZADO' OR motivo_rechazo IS NOT NULL),
    -- El estado actual es PENDIENTE o coincide con la última decisión
    CONSTRAINT chk_estado_coherente CHECK (estado = 'PENDIENTE' OR estado = ultima_decision),
    -- Solo se registran horas en proyectos donde el empleado está asignado
    CONSTRAINT fk_registro_asignacion FOREIGN KEY (empleado_id, proyecto_id)
        REFERENCES asignacion(empleado_id, proyecto_id),
    CONSTRAINT fk_registro_revisor FOREIGN KEY (revisado_por) REFERENCES usuario(id),
    -- Índice para buscar rápido los registros por proyecto y estado
    INDEX idx_registro_proyecto_estado (proyecto_id, estado)
);
