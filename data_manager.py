# data_manager.py
# Módulo de Datos: persistencia de patrones (CRUD sobre patrones.csv) y
# funciones de limpieza/normalización de texto.
# Esta es mi parte (Edison), según la matriz de responsabilidades del proyecto.

import csv
import os
import unicodedata

RUTA_PATRONES_DEFECTO = "patrones.csv"
CAMPOS = ["patron", "categoria", "nivel_alerta", "sugerencia"]


# ------------------------------------------------------------------
# NORMALIZACIÓN DE TEXTO
# ------------------------------------------------------------------
def normalizar_texto(texto):
    """
    Limpio el texto antes de buscar patrones: paso a minúsculas, quito tildes,
    quito signos de puntuación y colapso espacios repetidos. Esto es justo lo
    que recomienda la guía del proyecto para mejorar el matching exacto.
    """
    if texto is None:
        return ""

    texto = texto.lower().strip()

    # separo cada letra de su tilde (NFD) y descarto los acentos (categoría "Mn")
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")

    # me quedo solo con letras, números y espacios (fuera comas, puntos, signos, etc.)
    texto = "".join(c for c in texto if c.isalnum() or c.isspace())

    # colapso espacios duplicados en uno solo
    texto = " ".join(texto.split())

    return texto


# ------------------------------------------------------------------
# CRUD DE PATRONES (patrones.csv)
# ------------------------------------------------------------------
def cargar_patrones(ruta=RUTA_PATRONES_DEFECTO):
    """
    Leo los patrones desde el CSV y los devuelvo como una lista de diccionarios.
    Si el archivo no existe o está vacío, no truena el programa: devuelvo lista vacía.
    """
    patrones = []

    if not os.path.exists(ruta):
        return patrones  # archivo inexistente: lo manejo devolviendo lista vacía

    try:
        with open(ruta, newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            for fila in lector:
                patrones.append(fila)
    except (csv.Error, UnicodeDecodeError):
        return []  # archivo corrupto o con formato incorrecto: no rompo la ejecución

    return patrones


def guardar_patrones(patrones, ruta=RUTA_PATRONES_DEFECTO):
    """Reescribo el archivo CSV completo con la lista de patrones actual."""
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=CAMPOS)
        escritor.writeheader()
        for patron in patrones:
            escritor.writerow(patron)


def agregar_patron(patron, categoria, nivel_alerta, sugerencia, ruta=RUTA_PATRONES_DEFECTO):
    """Agrego un patrón nuevo (ya normalizado) a la lista y lo guardo en el CSV."""
    patrones = cargar_patrones(ruta)
    patrones.append({
        "patron": normalizar_texto(patron),
        "categoria": categoria,
        "nivel_alerta": nivel_alerta,
        "sugerencia": sugerencia
    })
    guardar_patrones(patrones, ruta)
    return patrones


def eliminar_patron(patron, ruta=RUTA_PATRONES_DEFECTO):
    """Elimino del CSV todas las filas cuyo patrón coincida (comparación normalizada)."""
    patron_norm = normalizar_texto(patron)
    patrones = cargar_patrones(ruta)
    patrones_filtrados = [p for p in patrones if p.get("patron") != patron_norm]
    guardar_patrones(patrones_filtrados, ruta)
    return patrones_filtrados


def modificar_categoria(patron, nueva_categoria, ruta=RUTA_PATRONES_DEFECTO):
    """Actualizo la categoría de un patrón que ya existe en el CSV."""
    patron_norm = normalizar_texto(patron)
    patrones = cargar_patrones(ruta)
    for p in patrones:
        if p.get("patron") == patron_norm:
            p["categoria"] = nueva_categoria
    guardar_patrones(patrones, ruta)
    return patrones


def modificar_nivel_alerta(patron, nuevo_nivel, ruta=RUTA_PATRONES_DEFECTO):
    """Actualizo el nivel de alerta de un patrón que ya existe en el CSV."""
    patron_norm = normalizar_texto(patron)
    patrones = cargar_patrones(ruta)
    for p in patrones:
        if p.get("patron") == patron_norm:
            p["nivel_alerta"] = nuevo_nivel
    guardar_patrones(patrones, ruta)
    return patrones
