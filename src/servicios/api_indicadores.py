"""Consulta de la UF a una API externa."""
import requests
from dominio.indicador import Indicador

# API pública de indicadores económicos de Chile
URL_INDICADORES = "https://api.boostr.cl/economy/indicators.json"


def extraer_primero(datos, codigo="uf"):
    """Saca el indicador del JSON. Acepta dos formatos: con 'data' o con 'serie'."""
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
    """Pide la UF a la API. El timeout evita que el programa se quede esperando."""
    respuesta = requests.get(URL_INDICADORES, timeout=(3, 5))
    # Si la API responde con un error HTTP se lanza una excepción
    respuesta.raise_for_status()
    datos = respuesta.json()
    return extraer_primero(datos, codigo="uf")