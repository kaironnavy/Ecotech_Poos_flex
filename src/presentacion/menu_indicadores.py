"""Menú de indicadores económicos (UF)."""
import sqlite3
import pymysql
from servicios.indicadores import actualizar_uf, consultar_uf

# Errores de BD de los dos motores
ErrorBD = (sqlite3.OperationalError, sqlite3.IntegrityError, pymysql.err.OperationalError, pymysql.err.IntegrityError)


def mostrar_indicador(indicador, origen):
    """Muestra la UF y de dónde salió el dato (api, respaldo o local)."""
    if indicador is None:
        print("No hay información disponible de UF en la base de datos local.")
        return
    print(
        f"Indicador: {indicador.codigo.upper()} | "
        f"Fecha publicada: {indicador.fecha} | "
        f"Valor: {indicador.valor} | "
        f"Origen: {origen}"
    )


def menu_indicadores(usuario_actual):
    """Cualquier usuario consulta la UF; solo el admin la actualiza desde la API."""
    while True:
        print("\n--- INDICADORES ECONÓMICOS (UF) ---")
        print("1. Consultar UF guardada (Local)")
        print("2. Actualizar UF desde API externa (Solo Admin)")
        print("0. Volver")
        opcion = input("Opción: ").strip()

        if opcion == "1":
            try:
                indicador, origen = consultar_uf(usuario_actual)
            except PermissionError as error:
                print(error)
            except ErrorBD:
                print("No se pudo completar la operación en la BD.")
            else:
                mostrar_indicador(indicador, origen)
        elif opcion == "2":
            try:
                indicador, origen = actualizar_uf(usuario_actual)
            except PermissionError as error:
                print(error)
            except ErrorBD:
                print("No se pudo completar la operación en la BD.")
            else:
                mostrar_indicador(indicador, origen)
        elif opcion == "0":
            break
        else:
            print("Elige 0, 1 o 2.")