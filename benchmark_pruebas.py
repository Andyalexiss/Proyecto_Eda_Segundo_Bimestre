# ============================================================================
# BANCO DE PRUEBAS Y BENCHMARKING — EDA II
# Genera los datos de las Tablas 14, 16, 17, 18 y 19 del informe final.
#
# Uso:  colocar este archivo junto a kmp.py, boyer_moore.py y data_manager.py
#       y ejecutar:   python benchmark_pruebas.py
# ============================================================================

import time
import statistics
from collections import Counter

from kmp import KMP
from boyer_moore import BoyerMoore
from data_manager import normalizar_texto

REPETICIONES = 2000      # promediado por caso
CALENTAMIENTO = 50       # ejecuciones descartadas antes de medir
UMBRAL_EMPATE = 0.03     # diferencia relativa por debajo de la cual se declara empate

# ----------------------------------------------------------------------------
# Banco de 20 casos de prueba (Tabla 14 del informe)
# ----------------------------------------------------------------------------
CASOS = [
    ("No entiendo la materia y creo que estoy muy mal.", "no entiendo la materia", "Riesgo Académico"),
    ("Estoy pensando en algo serio: quiero abandonar la carrera.", "quiero abandonar la carrera", "Intención de Abandono"),
    ("Necesito tutoría urgente para cálculo.", "necesito tutoría", "Solicitud de Ayuda"),
    ("NO TENGO INTERNET para conectarme hoy.", "no tengo internet", "Brecha Digital"),
    ("Me siento solo en la universidad, sin amigos.", "me siento solo en la universidad", "Adaptación"),
    ("La materia es difícil pero sí entiendo.", "no entiendo", "Riesgo Académico"),
    ("Siento que voy a perder el semestre este año.", "voy a perder el semestre", "Riesgo Académico"),
    ("He faltado bastante y estoy reprobando.", "estoy reprobando", "Riesgo Académico"),
    ("Ya no tengo motivación para estudiar.", "ya no tengo motivación", "Desmotivación"),
    ("Pienso que no me siento capaz de seguir.", "no me siento capaz", "Desmotivación"),
    ("Lamento decir que no puedo más con la carrera.", "no puedo más con la carrera", "Desmotivación"),
    ("Por favor necesito ayuda con esta tarea.", "necesito ayuda", "Solicitud de Ayuda"),
    ("Siento que no sé a quién acudir en este caso.", "no sé a quién acudir", "Solicitud de Ayuda"),
    ("Últimamente estoy muy estresado con los exámenes.", "estoy muy estresado", "Estrés Académico"),
    ("Siento que tengo demasiadas tareas pendientes.", "tengo demasiadas tareas", "Estrés Académico"),
    ("A veces no puedo dormir por estudiar tanto.", "no puedo dormir por estudiar", "Estrés Académico"),
    ("Siento que me cuesta adaptarme al ritmo.", "me cuesta adaptarme", "Adaptación"),
    ("No tengo computadora propia para los deberes.", "no tengo computadora", "Brecha Digital"),
    ("En las prácticas me siento excluido del grupo.", "me siento excluido", "Convivencia"),
    ("Todo marcha bien y apruebo mis materias.", "estoy reprobando", "Riesgo Académico"),
]


def medir(funcion, texto, patron, repeticiones=REPETICIONES):
    """Mide el tiempo promedio por ejecución en microsegundos."""
    for _ in range(CALENTAMIENTO):
        funcion(texto, patron)
    inicio = time.perf_counter()
    for _ in range(repeticiones):
        resultado = funcion(texto, patron)
    fin = time.perf_counter()
    return (fin - inicio) / repeticiones * 1e6, resultado


def tabla_pruebas():
    print("\n" + "=" * 104)
    print("TABLA 14 — RESULTADOS DE LAS PRUEBAS DE BÚSQUEDA")
    print("=" * 104)
    print(f"{'ID':>3} {'n':>4} {'m':>3} {'Det':>4} {'Posiciones':>12} {'KMP (us)':>10} {'B-M (us)':>10}  Ganador")
    print("-" * 104)

    filas = []
    for i, (mensaje, patron, categoria) in enumerate(CASOS, 1):
        texto_n = normalizar_texto(mensaje)
        patron_n = normalizar_texto(patron)

        kmp_us, pos_kmp = medir(KMP.buscar, texto_n, patron_n)
        bm_us, pos_bm = medir(BoyerMoore.buscar, texto_n, patron_n)

        # Verificación de equivalencia funcional entre ambos algoritmos
        assert pos_kmp == pos_bm, f"Discrepancia en el caso {i}: {pos_kmp} != {pos_bm}"

        if abs(kmp_us - bm_us) / max(kmp_us, bm_us) < UMBRAL_EMPATE:
            ganador = "Empate"
        else:
            ganador = "KMP" if kmp_us < bm_us else "Boyer-Moore"

        filas.append((kmp_us, bm_us, ganador))
        print(f"{i:>3} {len(texto_n):>4} {len(patron_n):>3} {'Sí' if pos_kmp else 'No':>4} "
              f"{str(pos_kmp):>12} {kmp_us:>10.2f} {bm_us:>10.2f}  {ganador}")

    k = [f[0] for f in filas]
    b = [f[1] for f in filas]

    print("\n" + "=" * 104)
    print("TABLA 17 — RESUMEN ESTADÍSTICO")
    print("=" * 104)
    print(f"{'Estadístico':<22}{'KMP (us)':>12}{'Boyer-Moore (us)':>20}{'Diferencia':>14}")
    print(f"{'Media':<22}{statistics.mean(k):>12.2f}{statistics.mean(b):>20.2f}"
          f"{(statistics.mean(b)/statistics.mean(k)-1)*100:>13.1f}%")
    print(f"{'Mediana':<22}{statistics.median(k):>12.2f}{statistics.median(b):>20.2f}"
          f"{(statistics.median(b)/statistics.median(k)-1)*100:>13.1f}%")
    print(f"{'Desviación estándar':<22}{statistics.stdev(k):>12.2f}{statistics.stdev(b):>20.2f}"
          f"{(statistics.stdev(b)/statistics.stdev(k)-1)*100:>13.1f}%")
    print(f"{'Mínimo':<22}{min(k):>12.2f}{min(b):>20.2f}")
    print(f"{'Máximo':<22}{max(k):>12.2f}{max(b):>20.2f}")

    print("\nTABLA 18 — RECUENTO DE PRUEBAS GANADAS")
    for nombre, cantidad in Counter(f[2] for f in filas).most_common():
        print(f"  {nombre:<14} {cantidad:>2} de {len(filas)}  ({cantidad/len(filas)*100:.0f} %)")


def tabla_escalabilidad():
    print("\n" + "=" * 104)
    print("TABLA 16 — ESCALABILIDAD SOBRE TEXTOS SINTÉTICOS")
    print("=" * 104)
    base = "hoy asisti a clases y todo estuvo tranquilo aunque la carga fue alta. "
    print(f"{'n':>8} {'patrón':<32}{'m':>4}{'KMP (us)':>14}{'B-M (us)':>14}{'Ventaja B-M':>14}")
    print("-" * 104)
    for tam in (1000, 10000, 100000):
        texto = (base * (tam // len(base) + 1))[:tam]
        for patron in ("estres", "no puedo mas con la carrera"):
            reps = 200 if tam <= 10000 else 20
            kmp_us, _ = medir(KMP.buscar, texto, patron, reps)
            bm_us, _ = medir(BoyerMoore.buscar, texto, patron, reps)
            print(f"{tam:>8} {patron:<32}{len(patron):>4}{kmp_us:>14.2f}{bm_us:>14.2f}"
                  f"{kmp_us/bm_us:>13.2f}x")


def tabla_escenarios_adversos():
    print("\n" + "=" * 104)
    print("TABLA 19 — ESCENARIOS ADVERSOS PARA BOYER-MOORE")
    print("=" * 104)
    escenarios = [
        ("Alfabeto unario", "a" * 20000, "a" * 30 + "b"),
        ("Patrón periódico", "a" * 20000, "a" * 29 + "ba"),
        ("Alfabeto binario", "ab" * 10000, "ab" * 15 + "ba"),
    ]
    print(f"{'Escenario':<20}{'n':>8}{'m':>5}{'KMP (us)':>14}{'B-M (us)':>14}{'Ventaja KMP':>14}")
    print("-" * 104)
    for nombre, texto, patron in escenarios:
        kmp_us, _ = medir(KMP.buscar, texto, patron, 200)
        bm_us, _ = medir(BoyerMoore.buscar, texto, patron, 200)
        print(f"{nombre:<20}{len(texto):>8}{len(patron):>5}{kmp_us:>14.1f}{bm_us:>14.1f}"
              f"{bm_us/kmp_us:>13.2f}x")


if __name__ == "__main__":
    print("BANCO DE PRUEBAS — KMP vs BOYER-MOORE")
    print(f"Repeticiones por caso: {REPETICIONES} | Calentamiento: {CALENTAMIENTO}")
    tabla_pruebas()
    tabla_escalabilidad()
    tabla_escenarios_adversos()
    print("\nEjecución finalizada. Copie los valores obtenidos a las tablas del informe.")