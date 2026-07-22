# ============================================================================
# MÓDULO DE BENCHMARKING Y COMPARACIÓN ALGORÍTMICA (KMP vs BOYER-MOORE)
# ============================================================================

import time
from data_manager import cargar_patrones, normalizar_texto
from kmp import KMP
from boyer_moore import BoyerMoore


def medir_tiempo_microsegundos(metodo_busqueda, texto, patron):
    """
    Ejecuta un método de búsqueda de clase y mide su tiempo en microsegundos (µs).
    """
    inicio = time.perf_counter()
    coincidencias = metodo_busqueda(texto, patron)
    fin = time.perf_counter()

    tiempo_us = (fin - inicio) * 1_000_000
    return coincidencias, round(tiempo_us, 2)


def ejecutar_benchmark(texto_normalizado):
    """
    Ejecuta la evaluación comparativa invocando a las clases KMP y BoyerMoore.
    """
    patrones_db = cargar_patrones()

    detectado = False
    patron_encontrado = ""
    categoria = "Sin Alerta"
    alerta = "Bajo"
    sugerencia = "Sin acción requerida."

    tiempo_total_kmp = 0.0
    tiempo_total_bm = 0.0

    posiciones_hit = []

    for item in patrones_db:
        patron_raw = item.get("patron", "")
        patron_norm = normalizar_texto(patron_raw)

        if not patron_norm:
            continue

        # 1. Búsqueda con la Clase KMP
        res_kmp, t_kmp = medir_tiempo_microsegundos(KMP.buscar, texto_normalizado, patron_norm)
        tiempo_total_kmp += t_kmp

        # 2. Búsqueda con la Clase BoyerMoore
        res_bm, t_bm = medir_tiempo_microsegundos(BoyerMoore.buscar, texto_normalizado, patron_norm)
        tiempo_total_bm += t_bm

        if (res_kmp or res_bm) and not detectado:
            detectado = True
            patron_encontrado = patron_raw
            categoria = item.get("categoria", "Riesgo Generico")
            alerta = item.get("nivel_alerta", "Medio")
            sugerencia = item.get("sugerencia", "Derivar a tutoría académica.")
            posiciones_hit = res_kmp if res_kmp else res_bm

    if tiempo_total_kmp < tiempo_total_bm:
        ganador = "KMP"
    elif tiempo_total_bm < tiempo_total_kmp:
        ganador = "Boyer-Moore"
    else:
        ganador = "Empate"

    return {
        "detectado": detectado,
        "patron": patron_encontrado if detectado else "Ninguno",
        "categoria": categoria,
        "alerta": alerta,
        "sugerencia": sugerencia,
        "posiciones": posiciones_hit,
        "ganador": ganador,
        "tiempos": {
            "kmp_us": round(tiempo_total_kmp, 2),
            "boyer_moore_us": round(tiempo_total_bm, 2)
        }
    }