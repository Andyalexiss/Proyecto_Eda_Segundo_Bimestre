# kmp.py
# Implementación manual pura del algoritmo Knuth-Morris-Pratt (KMP)

def computar_lps(patron):
    m = len(patron)
    lps = [0] * m
    longitud = 0
    i = 1

    while i < m:
        if patron[i] == patron[longitud]:
            longitud += 1
            lps[i] = longitud
            i += 1
        else:
            if longitud != 0:
                longitud = lps[longitud - 1]
            else:
                lps[i] = 0
                i += 1
    return lps


def buscar_kmp(texto, patron):
    """Retorna True si el patrón se encuentra dentro del texto usando KMP."""
    n = len(texto)
    m = len(patron)
    if m == 0:
        return False

    lps = computar_lps(patron)
    i = 0  # Índice para el texto
    j = 0  # Índice para el patrón

    while i < n:
        if patron[j] == texto[i]:
            i += 1
            j += 1
        if j == m:
            return True  # Patrón detectado
        elif i < n and patron[j] != texto[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    return False