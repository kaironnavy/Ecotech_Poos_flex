from getpass import getpass
import sqlite3
import pymysql
from servicios.autenticacion import autenticar

OperationalError = (sqlite3.OperationalError, pymysql.err.OperationalError)


def solicitar_login():
    nombre = input("Usuario: ")
    clave = getpass("Contraseña: ")
    try:
        usuario = autenticar(nombre, clave)
    except (TypeError, ValueError):
        print("No se pudo validar el acceso.")
        return None
    except OperationalError:
        print("Error de base de datos: no se pudo verificar la cuenta.")
        return None

    if usuario is None:
        print("Usuario o contraseña incorrectos.")
    else:
        print(f"Sesión iniciada correctamente ({usuario['nombre_usuario']} - Rol: {usuario['rol']}).")
    return usuario