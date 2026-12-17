"""Acceso a la tabla indicador (valores de la UF guardados)."""
from dominio.indicador import Indicador
from persistencia.conexion import abrir_conexion, obtener_motor


class IndicadorDAO:
    """Guarda y lee indicadores económicos."""
    @staticmethod
    def guardar(indicador):
        """Si ya hay un valor para ese código y fecha lo actualiza; si no, lo inserta."""
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"

        sql_existe = f"SELECT 1 FROM indicador WHERE codigo = {marcador} AND fecha = {marcador}"
        cursor.execute(sql_existe, (indicador.codigo, indicador.fecha))
        if cursor.fetchone():
            sql = f"UPDATE indicador SET valor = {marcador} WHERE codigo = {marcador} AND fecha = {marcador}"
            cursor.execute(sql, (indicador.valor, indicador.codigo, indicador.fecha))
        else:
            sql = f"INSERT INTO indicador (codigo, fecha, valor) VALUES ({marcador}, {marcador}, {marcador})"
            cursor.execute(sql, (indicador.codigo, indicador.fecha, indicador.valor))

        conexion.commit()
        conexion.close()
        return indicador

    @staticmethod
    def ultimo(codigo="uf"):
        """El valor más reciente guardado. Sirve de respaldo cuando la API falla."""
        conexion = abrir_conexion()
        cursor = conexion.cursor()
        marcador = "?" if obtener_motor() == "sqlite" else "%s"
        sql = f"""
        SELECT codigo, fecha, valor
        FROM indicador
        WHERE codigo = {marcador}
        ORDER BY fecha DESC
        LIMIT 1
        """
        cursor.execute(sql, (codigo.lower(),))
        fila = cursor.fetchone()
        conexion.close()
        if fila is None:
            return None
        return Indicador(codigo=fila[0], fecha=fila[1], valor=float(fila[2]))