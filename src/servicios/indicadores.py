import requests
from persistencia.indicador_dao import IndicadorDAO
from servicios.api_indicadores import obtener_uf
from servicios.permisos import exigir_admin, exigir_sesion


def actualizar_uf(usuario):
    exigir_admin(usuario)
    try:
        indicador = obtener_uf()
    except (requests.RequestException, ValueError):
        return IndicadorDAO.ultimo("uf"), "respaldo"
    IndicadorDAO.guardar(indicador)
    return indicador, "api"


def consultar_uf(usuario):
    exigir_sesion(usuario)
    return IndicadorDAO.ultimo("uf"), "local"