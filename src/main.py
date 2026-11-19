from persistencia.crear_bd import crear_tablas
from presentacion.menu_empleados import menu_empleados


if __name__ == "__main__":
    crear_tablas()
    menu_empleados()