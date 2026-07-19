# boyer_moore.py
# Implementación manual pura del algoritmo Boyer-Moore
# Esta es mi parte (Edison): el core del algoritmo, hecho desde cero,
# sin usar métodos como str.find() ni librerías de búsqueda.

def computar_last(patron):
    """
    Construyo la función last(c), igual a la que vimos en la diapositiva de clase.
    Para cada carácter del patrón guardo el índice de su última aparición (la más
    a la derecha). Si un carácter se repite, la última vez que aparece sobrescribe
    a la anterior, que es justo el comportamiento que necesito.
    """
    last = {}
    for k in range(len(patron)):
        last[patron[k]] = k
    return last


def buscar_boyer_moore(texto, patron):
    """
    Aquí está el corazón de Boyer-Moore.
    Retorna True si el patrón se encuentra dentro del texto, False si no.
    Mantengo la misma firma booleana que buscar_kmp() en kmp.py para que
    benchmarking.py pueda comparar ambos algoritmos sin cambios adicionales.
    """
    n, m = len(texto), len(patron)

    if m == 0:  # búsqueda de un patrón vacío: no tiene sentido comparar
        return False

    last = computar_last(patron)

    i = m - 1  # heurística espejo: empiezo a comparar desde el final del patrón
    k = m - 1  # último índice del patrón

    while i < n:
        if texto[i] == patron[k]:
            if k == 0:
                return True  # coincidencia completa: el patrón empieza en el índice i
            else:
                # sigo comparando hacia la izquierda (retrocedo en ambas cadenas)
                i -= 1
                k -= 1
        else:
            # heurística de salto de caracteres: uso last() para saber cuánto
            # puedo desplazar el patrón sin arriesgarme a saltar una coincidencia
            j = last.get(texto[i], -1)  # -1 si el carácter no está en el patrón
            i += m - min(k, j + 1)
            k = m - 1  # vuelvo a empezar la comparación desde el final del patrón
    return False


def buscar_boyer_moore_posiciones(texto, patron):
    """
    Variante que devuelve TODAS las posiciones donde aparece el patrón, en vez
    de solo True/False. La dejo lista para cuando conectemos el reporte de
    posiciones en la interfaz (lo pide el enunciado del proyecto), pero no
    reemplaza a buscar_boyer_moore() para no romper lo que ya usa Andy en
    benchmarking.py.
    """
    n, m = len(texto), len(patron)
    posiciones = []

    if m == 0:
        return posiciones

    last = computar_last(patron)
    i = m - 1
    k = m - 1

    while i < n:
        if texto[i] == patron[k]:
            if k == 0:
                posiciones.append(i)  # guardo la posición y sigo buscando más ocurrencias
                i += m  # desplazo el patrón completo más allá de esta coincidencia
                k = m - 1
            else:
                i -= 1
                k -= 1
        else:
            j = last.get(texto[i], -1)
            i += m - min(k, j + 1)
            k = m - 1

    return posiciones
