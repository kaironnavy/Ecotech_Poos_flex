"""Punto de entrada de EcoTech.

El código está separado en capas: presentacion (menús de consola), servicios
(permisos y reglas de cada proceso), dominio (clases y validaciones) y
persistencia (conexión y consultas SQL).
"""
from persistencia.conexion import ERRORES_BD
from persistencia.crear_bd import crear_tablas
from persistencia.semillas import cargar_semillas
from presentacion.menu_empleados import menu_empleados
from presentacion.menu_usuario import solicitar_login


def main():
    """Prepara la BD y muestra el menú de inicio hasta que el usuario sale."""
    try:
        # Crea las tablas que falten y carga los datos de prueba
        crear_tablas()
        cargar_semillas()
    except ERRORES_BD:
        # Si la BD no responde se informa sin mostrar detalles internos
        print("No se pudo preparar la base de datos. Revise la configuración del archivo .env.")
        return
    # Por ejemplo, si una clave de prueba del .env es muy corta
    except ValueError as error:
        print(f"Revise las claves de prueba del archivo .env: {error}")
        return

    # Menú de inicio
    while True:
        print("\n=== BIENVENIDO A ECOTECH ===")
        print("1. Iniciar sesión")
        print("0. Salir")
        opcion = input("Opción: ").strip()

        if opcion == "1":
            # solicitar_login() devuelve la sesión (un diccionario) o None si el login falla
            usuario_actual = solicitar_login()
            if usuario_actual is not None:
                menu_empleados(usuario_actual)
                # Al volver del menú se cierra la sesión
                usuario_actual = None
        elif opcion == "0":
            break
        else:
            print("Elige 0 o 1.")


if __name__ == "__main__":
    main()
