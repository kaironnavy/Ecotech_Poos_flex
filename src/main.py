from persistencia.conexion import ERRORES_BD
from persistencia.crear_bd import crear_tablas
from persistencia.semillas import cargar_semillas
from presentacion.menu_empleados import menu_empleados
from presentacion.menu_usuario import solicitar_login


def main():
    try:
        crear_tablas()
        cargar_semillas()
    except ERRORES_BD:
        # Unidad 4: si la BD no responde se informa sin mostrar detalles internos
        print("No se pudo preparar la base de datos. Revise la configuración del archivo .env.")
        return
    except ValueError as error:
        print(f"Revise las claves de prueba del archivo .env: {error}")
        return

    while True:
        print("\n=== BIENVENIDO A ECOTECH ===")
        print("1. Iniciar sesión")
        print("0. Salir")
        opcion = input("Opción: ").strip()

        if opcion == "1":
            usuario_actual = solicitar_login()
            if usuario_actual is not None:
                menu_empleados(usuario_actual)
                usuario_actual = None
        elif opcion == "0":
            break
        else:
            print("Elige 0 o 1.")


if __name__ == "__main__":
    main()
