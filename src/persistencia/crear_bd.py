"""Creación de las tablas con los scripts de la carpeta sql/."""
import os
import sys

# Permite ejecutar este archivo directamente (python src/persistencia/crear_bd.py)
RUTA_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if RUTA_SRC not in sys.path:
    sys.path.insert(0, RUTA_SRC)

from persistencia.conexion import obtener_motor, transaccion

# Los scripts SQL de cada motor están en la carpeta sql/ del proyecto
CARPETA_SQL = os.path.join(os.path.dirname(RUTA_SRC), "sql")
# Primero las tablas que dependen de otras, por las claves foráneas
TABLAS_EN_ORDEN_DE_BORRADO = [
    "registro_horas", "asignacion", "proyecto", "usuario", "empleado", "departamento", "indicador",
]


def leer_sentencias(nombre_archivo):
    """Lee un script .sql y lo separa en sentencias (ignora líneas de comentario)."""
    ruta = os.path.join(CARPETA_SQL, nombre_archivo)
    with open(ruta, encoding="utf-8") as archivo:
        lineas = [linea for linea in archivo if not linea.strip().startswith("--")]
    return [s.strip() for s in "".join(lineas).split(";") if s.strip()]


def columnas_de(cursor, tabla):
    """Nombres de las columnas de una tabla (cada motor lo consulta distinto)."""
    if obtener_motor() == "sqlite":
        cursor.execute(f"PRAGMA table_info({tabla})")
        return {fila[1] for fila in cursor.fetchall()}
    cursor.execute(
        "SELECT COLUMN_NAME FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s",
        (tabla,),
    )
    return {fila[0] for fila in cursor.fetchall()}


def crear_tablas():
    """Crea las tablas que falten y actualiza una BD de la versión anterior.

    No borra datos: usa CREATE TABLE IF NOT EXISTS y solo agrega las
    columnas nuevas de proyecto cuando todavía no existen.
    """
    motor = obtener_motor()
    with transaccion() as cursor:
        for sentencia in leer_sentencias(f"{motor}_esquema.sql"):
            cursor.execute(sentencia)
        # Si proyecto no tiene la columna estado, la BD es de la versión anterior
        if "estado" not in columnas_de(cursor, "proyecto"):
            for sentencia in leer_sentencias(f"{motor}_actualizacion.sql"):
                cursor.execute(sentencia)


def borrar_tablas():
    """Solo para pruebas automáticas: deja la BD vacía."""
    with transaccion() as cursor:
        for tabla in TABLAS_EN_ORDEN_DE_BORRADO:
            cursor.execute(f"DROP TABLE IF EXISTS {tabla}")


if __name__ == "__main__":
    crear_tablas()
    print("Base de datos preparada correctamente.")
