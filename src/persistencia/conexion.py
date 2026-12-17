import os
import sqlite3
from contextlib import contextmanager

import pymysql
from dotenv import load_dotenv

load_dotenv()

# Errores de cualquiera de los dos motores, para capturarlos en servicios y menús
ERRORES_BD = (sqlite3.Error, pymysql.err.MySQLError)


def obtener_motor():
    return os.getenv("DB_ENGINE", "sqlite").lower()


def marcador():
    """Marcador de parámetros del motor: siempre consultas parametrizadas."""
    return "?" if obtener_motor() == "sqlite" else "%s"


def abrir_conexion():
    motor = obtener_motor()
    if motor == "sqlite":
        conexion = sqlite3.connect(os.getenv("DB_NAME", "ecotech.db"))
        # SQLite trae las claves foráneas desactivadas: se activan en cada conexión.
        # Sin esto se podía borrar un empleado con cuenta o un departamento con empleados.
        conexion.execute("PRAGMA foreign_keys = ON")
        return conexion
    if motor == "mysql":
        return pymysql.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            charset="utf8mb4",
        )
    raise ValueError(f"Motor no soportado: {motor}")


@contextmanager
def transaccion():
    """Abre conexión y cursor; confirma (commit) si todo sale bien y deshace
    (rollback) si algo falla. Así un cambio de estado y sus datos (motivo,
    responsable, fecha) se guardan juntos o no se guardan."""
    conexion = abrir_conexion()
    cursor = conexion.cursor()
    try:
        yield cursor
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()
