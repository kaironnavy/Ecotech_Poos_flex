import requests
from dominio.indicador import Indicador

URL_INDICADORES = "https://api.boostr.cl/economy/indicators.json"


def extraer_primero(datos, codigo="uf"):
    if not isinstance(datos, dict):
        raise ValueError("Formato JSON inesperado desde el proveedor.")

    if "data" in datos and isinstance(datos["data"], dict):
        bloque = datos["data"].get(codigo)
        if not isinstance(bloque, dict):
            raise ValueError(f"No se encontró el indicador '{codigo}' en la respuesta.")
        return Indicador(codigo=codigo, fecha=bloque.get("date"), valor=bloque.get("value"))

    serie = datos.get("serie")
    if not isinstance(serie, list) or not serie:
        raise ValueError("La serie de observaciones está vacía o es inválida.")
    primero = serie[0]
    return Indicador(
        codigo=datos.get("codigo", codigo),
        fecha=primero.get("fecha"),
        valor=primero.get("valor"),
    )


def obtener_uf():
    respuesta = requests.get(URL_INDICADORES, timeout=(3, 5))
    respuesta.raise_for_status()
    datos = respuesta.json()
    return extraer_primero(datos, codigo="uf")