# ============================================================================
# ALGORITMO BOYER-MOORE (REGLA DEL CARÁCTER MALO)
# ============================================================================

class BoyerMoore:
    """
    Implementación propia del algoritmo Boyer-Moore.
    Aplica la regla del Carácter Malo (Bad Character Rule) para realizar saltos eficientes.
    """

    @staticmethod
    def construir_tabla_caracter_malo(patron):
        """Construye la tabla de saltos según la regla del carácter malo."""
        m = len(patron)
        tabla = {}
        for i in range(m - 1):
            tabla[patron[i]] = i
        return tabla

    @classmethod
    def buscar(cls, texto, patron):
        """
        Ejecuta la búsqueda manual del patrón en el texto mediante Boyer-Moore.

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

        tabla_malo = cls.construir_tabla_caracter_malo(patron)
        coincidencias = []
        s = 0  # Desplazamiento del patrón sobre el texto

        while s <= n - m:
            j = m - 1

            # Comparación de derecha a izquierda
            while j >= 0 and patron[j] == texto[s + j]:
                j -= 1

            if j < 0:
                coincidencias.append(s)
                s += (m - tabla_malo.get(texto[s + m], -1)) if s + m < n else 1
            else:
                caracter_fallo = texto[s + j]
                ultimo_indice = tabla_malo.get(caracter_fallo, -1)
                s += max(1, j - ultimo_indice)

        return coincidencias