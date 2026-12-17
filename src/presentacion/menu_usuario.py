"""Inicio de sesión por consola."""
from getpass import getpass
import sqlite3
import pymysql
from servicios.autenticacion import autenticar

OperationalError = (sqlite3.OperationalError, pymysql.err.OperationalError)


def solicitar_login():
    """Pide usuario y contraseña. Retorna la sesión (diccionario) o None."""
    nombre = input("Usuario: ")
    # getpass no muestra la contraseña mientras se escribe
    clave = getpass("Contraseña: ")
    try:
        usuario = autenticar(nombre, clave)
    # Nombre de usuario con largo o caracteres no permitidos
    except (TypeError, ValueError):
        print("No se pudo validar el acceso.")
        return None
    except OperationalError:
        print("Error de base de datos: no se pudo verificar la cuenta.")
        return None

    if usuario is None:
        # No se dice cuál de los dos datos está mal
        print("Usuario o contraseña incorrectos.")
    else:
        print(f"Sesión iniciada correctamente ({usuario['nombre_usuario']} - Rol: {usuario['rol']}).")
    return usuario