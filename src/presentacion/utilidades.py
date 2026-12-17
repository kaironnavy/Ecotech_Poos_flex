"""Funciones de apoyo para los menús de horas y de revisión."""
from dominio.errores import ReglaNegocioError
from persistencia.conexion import ERRORES_BD


def ejecutar(accion, mensaje_exito=""):
    """Ejecuta una operación de un servicio y muestra el éxito SOLO si no hubo error.

    Los mensajes no muestran detalles internos de la BD (no se exponen tablas,
    consultas ni credenciales).
    """
    try:
        resultado = accion()
    except PermissionError as error:
        print(f"Acceso denegado: {error}")
    except (ValueError, ReglaNegocioError, LookupError) as error:
        print(f"No se pudo completar: {error}")
    except ERRORES_BD:
        print("Error de base de datos: la operación no se realizó.")
    else:
        if mensaje_exito:
            print(mensaje_exito)
        return resultado
    return None


def pedir_entero(mensaje):
    """Pide un entero mayor que 0. Si no es válido avisa y retorna None."""
    texto = input(mensaje).strip()
    try:
        valor = int(texto)
        if valor <= 0:
            raise ValueError
    except ValueError:
        print("Ingresa un entero mayor que 0.")
        return None
    return valor


def pedir_horas(mensaje="Horas trabajadas: "):
    """Acepta punto o coma decimal (7.5 o 7,5). El rango lo valida el dominio."""
    texto = input(mensaje).strip().replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        print("Las horas deben ser un número (ej. 7.5).")
        return None


def mostrar_registros(registros, titulo):
    """Imprime una lista de registros de horas."""
    print(f"\n--- {titulo} ---")
    if not registros:
        print("No hay registros.")
    for registro in registros:
        print(registro.mostrar_datos())
