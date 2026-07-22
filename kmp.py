# ============================================================================
# ALGORITMO KNUTH-MORRIS-PRATT (KMP)
# ============================================================================

class KMP:
    """
    Implementación propia del algoritmo Knuth-Morris-Pratt (KMP).
    Aprovecha la tabla LPS (Longest Prefix Suffix) para evitar retrocesos en el texto.
    """

    @staticmethod
    def computar_lps(patron):
        """Calcula el vector LPS (Longest Prefix Suffix) para el patrón."""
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

    @classmethod
    def buscar(cls, texto, patron):
        """
        Ejecuta la búsqueda manual del patrón en el texto mediante KMP.

        :param texto: Texto normalizado donde buscar.
        :param patron: Patrón normalizado a encontrar.
        :return: Lista con los índices de inicio donde coincide el patrón.
        """
        if not patron or not texto:
            return []

        n = len(texto)
        m = len(patron)

        if m > n:
            return []

        lps = cls.computar_lps(patron)
        coincidencias = []

        i = 0  # Índice en el texto
        j = 0  # Índice en el patrón

        while i < n:
            if patron[j] == texto[i]:
                i += 1
                j += 1

            if j == m:
                coincidencias.append(i - j)
                j = lps[j - 1]
            elif i < n and patron[j] != texto[i]:
                if j != 0:
                    j = lps[j - 1]
                else:
                    i += 1

        return coincidencias