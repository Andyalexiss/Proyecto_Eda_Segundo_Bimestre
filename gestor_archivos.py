# ============================================================================
# MÓDULO DE GESTIÓN DE ARCHIVOS (GESTOR_ARCHIVOS.PY)
# ============================================================================

import os
class GestorArchivos:
    """
    Clase encargada de la carga, lectura, validación y exportación de archivos
    de texto (.txt) y (.csv) para el sistema de bienestar EPN.
    """

    @staticmethod
    def cargar_texto(ruta_archivo):
        """
        Carga y valida el contenido de un archivo .txt o .csv.

        :param ruta_archivo: Ruta absoluta o relativa del archivo a leer.
        :return: String con el contenido completo del archivo.
        :raises FileNotFoundError: Si el archivo no existe.
        :raises ValueError: Si la extensión no es válida o el archivo está vacío.
        """
        if not os.path.exists(ruta_archivo):
            raise FileNotFoundError(f"No se encontró el archivo en: {ruta_archivo}")

        # Validar extensión exigida por la rúbrica (.txt o .csv)
        ext = os.path.splitext(ruta_archivo)[1].lower()
        if ext not in ['.txt', '.csv']:
            raise ValueError("Formato no soportado. Debes seleccionar un archivo .txt o .csv")

        # Lectura con codificación UTF-8 segura
        with open(ruta_archivo, 'r', encoding='utf-8', errors='ignore') as f:
            contenido = f.read()

        # Validación de archivo sin texto
        if not contenido.strip():
            raise ValueError("El archivo seleccionado está completamente vacío.")

        return contenido

    @staticmethod
    def guardar_reporte(ruta_archivo, contenido):
        """
        Exporta el historial de alertas o reportes del coordinador a un archivo (.txt o .csv).

        :param ruta_archivo: Ruta donde se guardará el reporte.
        :param contenido: Texto o datos formateados para escribir.
        :return: True si se guardó con éxito.
        :raises IOError: Si ocurre un error de escritura en disco.
        """
        try:
            with open(ruta_archivo, 'w', encoding='utf-8') as f:
                f.write(contenido)
            return True
        except Exception as e:
            raise IOError(f"No se pudo guardar el archivo de reporte: {e}")