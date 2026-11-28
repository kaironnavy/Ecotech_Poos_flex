import os
import sys

# Permite ejecutar este archivo directamente (python src/persistencia/crear_bd.py)
RUTA_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if RUTA_SRC not in sys.path:
    sys.path.insert(0, RUTA_SRC)

from persistencia.conexion import abrir_conexion, obtener_motor


def crear_tablas():
    conexion = abrir_conexion()
    cursor = conexion.cursor()

    if obtener_motor() == "sqlite":
        sql_departamento = """
        CREATE TABLE IF NOT EXISTS departamento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE
        )
        """
        sql_empleado = """
        CREATE TABLE IF NOT EXISTS empleado (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT NOT NULL UNIQUE,
            direccion TEXT NOT NULL,
            salario REAL NOT NULL,
            fecha_contrato TEXT NOT NULL,
            departamento_id INTEGER NULL,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id)
        )
        """
        sql_proyecto = """
        CREATE TABLE IF NOT EXISTS proyecto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL
        )
        """
        sql_usuario = """
        CREATE TABLE IF NOT EXISTS usuario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_usuario TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            empleado_id INTEGER NOT NULL UNIQUE,
            rol TEXT NOT NULL DEFAULT 'empleado',
            FOREIGN KEY (empleado_id) REFERENCES empleado(id)
        )
        """
        sql_indicador = """
        CREATE TABLE IF NOT EXISTS indicador (
            codigo VARCHAR(10) NOT NULL,
            fecha CHAR(10) NOT NULL,
            valor DOUBLE NOT NULL,
            PRIMARY KEY (codigo, fecha)
        )
        """
    else:
        sql_departamento = """
        CREATE TABLE IF NOT EXISTS departamento (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL UNIQUE
        )
        """
        sql_empleado = """
        CREATE TABLE IF NOT EXISTS empleado (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL,
            correo VARCHAR(150) NOT NULL UNIQUE,
            direccion VARCHAR(150) NOT NULL,
            salario DECIMAL(10, 2) NOT NULL,
            fecha_contrato DATE NOT NULL,
            departamento_id INT NULL,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id)
        )
        """
        sql_proyecto = """
        CREATE TABLE IF NOT EXISTS proyecto (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL
        )
        """
        sql_usuario = """
        CREATE TABLE IF NOT EXISTS usuario (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            empleado_id INT NOT NULL UNIQUE,
            rol VARCHAR(20) NOT NULL DEFAULT 'empleado',
            FOREIGN KEY (empleado_id) REFERENCES empleado(id)
        )
        """
        sql_indicador = """
        CREATE TABLE IF NOT EXISTS indicador (
            codigo VARCHAR(10) NOT NULL,
            fecha CHAR(10) NOT NULL,
            valor DOUBLE NOT NULL,
            PRIMARY KEY (codigo, fecha)
        )
        """

    cursor.execute(sql_departamento)
    cursor.execute(sql_empleado)
    cursor.execute(sql_proyecto)
    cursor.execute(sql_usuario)
    cursor.execute(sql_indicador)
    conexion.commit()
    conexion.close()


if __name__ == "__main__":
    crear_tablas()
    print("Base de datos preparada correctamente.")