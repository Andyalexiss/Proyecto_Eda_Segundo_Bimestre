# ============================================================================
# ALGORITMO BOYER-MOORE (REGLA DEL CARACTER MALO)
# ============================================================================

class BoyerMoore:
    """Implementacion propia de Boyer-Moore con la regla del caracter malo."""

    @staticmethod
    def construir_tabla_ultimo_indice(patron):
        tabla = {}
        for indice, caracter in enumerate(patron):
            tabla[caracter] = indice
        return tabla

    @classmethod
    def buscar(cls, texto, patron):
        if not patron or not texto:
            return []
        n, m = len(texto), len(patron)
        if m > n:
            return []
        tabla = cls.construir_tabla_ultimo_indice(patron)
        coincidencias = []
        s = 0
        while s <= n - m:
            j = m - 1
            while j >= 0 and patron[j] == texto[s + j]:
                j -= 1
            if j < 0:
                coincidencias.append(s)
                s += 1
            else:
                ultimo = tabla.get(texto[s + j], -1)
                s += max(1, j - ultimo)
        return coincidencias