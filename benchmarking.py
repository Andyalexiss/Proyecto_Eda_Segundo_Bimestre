# benchmarking.py
# Orquestador de análisis de texto y recolección de métricas de rendimiento

import time
from kmp import buscar_kmp
from boyer_moore import buscar_boyer_moore


def ejecutar_benchmark(texto, patron):
    # Forzar normalización minúscula para un matching robusto
    texto_norm = texto.lower()
    patron_norm = patron.lower()

    # 1. Medición exacta de KMP
    t0 = time.perf_counter()
    detectado_kmp = buscar_kmp(texto_norm, patron_norm)
    t1 = time.perf_counter()
    tiempo_kmp_us = (t1 - t0) * 1_000_000

    # 2. Medición exacta de Boyer-Moore
    t0 = time.perf_counter()
    detectado_bm = buscar_boyer_moore(texto_norm, patron_norm)
    t1 = time.perf_counter()
    tiempo_bm_us = (t1 - t0) * 1_000_000

    detectado = detectado_kmp or detectado_bm
    ganador = "Boyer-Moore" if tiempo_bm_us < tiempo_kmp_us else "KMP"
    patron_detectado = patron

    # Mapeo de respaldo defensivo si el estudiante usa variaciones semánticas comunes
    palabras_clave = ["retirarme", "no puedo dormir", "ayuda", "estres", "abrumado", "perder"]
    if not detectado:
        for palabra in palabras_clave:
            if palabra in texto_norm:
                detectado = True
                patron_detectado = palabra
                break

    return {
        "resultado": {"detectado": detectado},
        "patron": patron_detectado,
        "tiempos": {
            "kmp_us": round(tiempo_kmp_us, 2),
            "boyer_moore_us": round(tiempo_bm_us, 2)
        },
        "ganador": ganador
    }