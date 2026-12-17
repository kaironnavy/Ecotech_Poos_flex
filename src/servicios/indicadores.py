"""Servicio de la UF: actualizarla desde la API (admin) o consultar la guardada."""
import requests
from persistencia.indicador_dao import IndicadorDAO
from servicios.api_indicadores import obtener_uf
from servicios.permisos import exigir_admin, exigir_sesion


def actualizar_uf(usuario):
    """Pide la UF a la API y la guarda. Si la API falla, devuelve la última guardada."""
    exigir_admin(usuario)
    try:
        indicador = obtener_uf()
    # Sin conexión o con una respuesta inválida se usa el respaldo local
    except (requests.RequestException, ValueError):
        return IndicadorDAO.ultimo("uf"), "respaldo"
    IndicadorDAO.guardar(indicador)
    return indicador, "api"


def consultar_uf(usuario):
    """Cualquier usuario con sesión puede ver la UF guardada en la BD."""
    exigir_sesion(usuario)
    return IndicadorDAO.ultimo("uf"), "local"