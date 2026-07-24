# ============================================================================
# MÓDULO DE PROCESAMIENTO Y GESTIÓN DE DATOS (DATA MANAGER)
# ============================================================================

import csv
import os
import unicodedata
def normalizar_texto(texto):
    """
    Normaliza una cadena: convierte a minúsculas y elimina tildes/diacríticos.
    """
    if not texto:
        return ""
    texto = texto.lower()
    # Elimina caracteres con tilde conservando la letra base
    texto = ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )
    return texto.strip()


def cargar_patrones(ruta_archivo="patrones.csv"):
    """
    Carga la lista de patrones como diccionarios con metadatos
    (patron, categoria, nivel_alerta, sugerencia).
    """
    patrones = []
    if not os.path.exists(ruta_archivo):
        return patrones

    ext = os.path.splitext(ruta_archivo)[1].lower()

    try:
        with open(ruta_archivo, mode='r', encoding='utf-8', errors='ignore') as f:
            if ext == '.csv':
                lector = csv.DictReader(f)
                # Si el CSV tiene la cabecera adecuada con "patron"
                if lector.fieldnames and "patron" in lector.fieldnames:
                    for fila in lector:
                        patron_val = fila.get("patron", "").strip()
                        if patron_val and not patron_val.startswith("#"):
                            patrones.append({
                                "patron": patron_val,
                                "categoria": fila.get("categoria", "Riesgo Académico").strip(),
                                "nivel_alerta": fila.get("nivel_alerta", "Medio").strip(),
                                "alerta": fila.get("nivel_alerta", "Medio").strip(),
                                "sugerencia": fila.get("sugerencia", "Derivar a tutoría.").strip()
                            })
                else:
                    # Respaldo si el CSV no tiene nombres de columna en la cabecera
                    f.seek(0)
                    lector_raw = csv.reader(f)
                    for fila in lector_raw:
                        if fila and not fila[0].startswith("#"):
                            patrones.append({
                                "patron": fila[0].strip(),
                                "categoria": fila[1].strip() if len(fila) > 1 else "Riesgo Académico",
                                "nivel_alerta": fila[2].strip() if len(fila) > 2 else "Medio",
                                "alerta": fila[2].strip() if len(fila) > 2 else "Medio",
                                "sugerencia": fila[3].strip() if len(fila) > 3 else "Derivar a tutoría."
                            })
            else:
                # Para archivos de texto (.txt) simple (un patrón por línea)
                for linea in f:
                    linea_limpia = linea.strip()
                    if linea_limpia and not linea_limpia.startswith("#"):
                        patrones.append({
                            "patron": linea_limpia,
                            "categoria": "Riesgo Académico",
                            "nivel_alerta": "Medio",
                            "alerta": "Medio",
                            "sugerencia": "Derivar a tutoría."
                        })
    except Exception as e:
        print(f"Error al cargar patrones desde {ruta_archivo}: {e}")

    return patrones


def guardar_patrones(patrones, ruta_archivo="patrones.csv"):
    """
    Guarda la lista de diccionarios de patrones en el archivo CSV.
    Permite que los cambios realizados en el Dashboard del Coordinador se persistan.
    """
    campos = ["patron", "categoria", "nivel_alerta", "sugerencia"]
    try:
        with open(ruta_archivo, mode='w', encoding='utf-8', newline='') as f:
            escritor = csv.DictWriter(f, fieldnames=campos)
            escritor.writeheader()
            for p in patrones:
                escritor.writerow({
                    "patron": p.get("patron", ""),
                    "categoria": p.get("categoria", "Riesgo Académico"),
                    "nivel_alerta": p.get("nivel_alerta") or p.get("alerta") or "Medio",
                    "sugerencia": p.get("sugerencia", "Derivar a tutoría.")
                })
        return True
    except Exception as e:
        print(f"Error al guardar patrones en {ruta_archivo}: {e}")
        return False