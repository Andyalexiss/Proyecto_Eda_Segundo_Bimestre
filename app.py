# ============================================================================
# CONTROLADOR PRINCIPAL DE LA APLICACIÓN (APP.PY)
# Sistema de Detección Temprana y Analítica de Bienestar — EPN
#
# Ejecución:  python app.py
# ============================================================================

import os
import json
import time
import tkinter as tk

from config import (
    FONDO, TITULO_SISTEMA, VENTANA_ANCHO, VENTANA_ALTO,
    VENTANA_MIN_ANCHO, VENTANA_MIN_ALTO
)
from usuario import Usuario
from kmp import KMP
from boyer_moore import BoyerMoore
from data_manager import normalizar_texto, cargar_patrones

from pantalla_login import PantallaLogin
from panel_estudiante import PanelEstudiante
from dashboard_coordinador import (
    DashboardCoordinador, cargar_casos_de_disco, guardar_casos_en_disco
)

ARCHIVO_PATRONES = "patrones.csv"

# Prioridad usada para decidir cuál alerta se reporta cuando un mensaje
# activa más de un patrón simultáneamente.
PRIORIDAD_ALERTA = {"Alto": 3, "Crítico": 3, "Medio": 2, "Bajo": 1}


class AppBienestarEPN(tk.Tk):
    """
    Controlador principal del sistema.

    Responsabilidades:
      - Navegación entre las vistas (login, estudiante, coordinador).
      - Gestión de la sesión activa y de la base de usuarios.
      - Caché del catálogo de patrones compartido con el módulo CRUD.
      - Ejecución comparativa de KMP y Boyer-Moore sobre cada mensaje.
      - Persistencia de los casos procesados.
    """

    def __init__(self):
        super().__init__()

        self.title(TITULO_SISTEMA)
        self.geometry(f"{VENTANA_ANCHO}x{VENTANA_ALTO}")
        self.minsize(VENTANA_MIN_ANCHO, VENTANA_MIN_ALTO)
        self.configure(bg=FONDO)

        # --------------------------------------------------------------------
        # 1. ESTADO GLOBAL DE LA APLICACIÓN
        # --------------------------------------------------------------------
        self.usuario_actual = None
        self.base_usuarios = self._crear_base_usuarios()
        self.patrones_cache = self._cargar_catalogo_patrones()
        self.datos_alertas = cargar_casos_de_disco()
        self._contador_casos = self._calcular_contador_inicial()

        # --------------------------------------------------------------------
        # 2. CONTENEDOR DE VISTAS
        # --------------------------------------------------------------------
        contenedor = tk.Frame(self, bg=FONDO)
        contenedor.pack(fill=tk.BOTH, expand=True)
        contenedor.grid_rowconfigure(0, weight=1)
        contenedor.grid_columnconfigure(0, weight=1)

        self.pantallas = {}
        for ClaseVista in (PantallaLogin, PanelEstudiante, DashboardCoordinador):
            vista = ClaseVista(contenedor, self)
            self.pantallas[ClaseVista.__name__] = vista
            vista.grid(row=0, column=0, sticky="nsew")

        self.mostrar_pantalla("PantallaLogin")

    # ========================================================================
    # INICIALIZACIÓN DE DATOS
    # ========================================================================
    def _crear_base_usuarios(self):
        """Base de usuarios de demostración con contraseñas cifradas en SHA-256."""
        usuarios = [
            Usuario("estudiante@epn.edu.ec", "epn2026",
                    "Andy Cabrera Torres", "Estudiante del Campus"),
            Usuario("edison@epn.edu.ec", "epn2026",
                    "Edison Soto Pérez", "Estudiante del Campus"),
            Usuario("coordinador@epn.edu.ec", "epn2026",
                    "Coord. Fernanda Vásquez", "Coordinador de Bienestar / Tutor"),
            Usuario("tutor@epn.edu.ec", "epn2026",
                    "Ing. Marco Salazar", "Tutor Académico"),
        ]
        return {u.username: u for u in usuarios}

    def _cargar_catalogo_patrones(self):
        """
        Carga el catálogo desde patrones.csv y normaliza las claves.

        El módulo CRUD (gestion_patrones.py) trabaja con la clave 'alerta',
        mientras que data_manager.py persiste la clave 'nivel_alerta'. Aquí se
        mantienen ambas sincronizadas para que los dos módulos operen sobre la
        misma información sin perder datos.
        """
        patrones = cargar_patrones(ARCHIVO_PATRONES)

        if not patrones:
            print(f"[AVISO] No se encontró '{ARCHIVO_PATRONES}' o está vacío. "
                  f"El sistema arrancará sin patrones cargados.")

        for p in patrones:
            nivel = p.get("nivel_alerta") or p.get("alerta") or "Medio"
            p["nivel_alerta"] = nivel
            p["alerta"] = nivel
        return patrones

    def _calcular_contador_inicial(self):
        """Continúa la numeración de casos a partir de los ya persistidos."""
        maximo = 0
        for caso in self.datos_alertas:
            codigo = str(caso.get("codigo", caso.get("id", "")))
            sufijo = codigo.split("-")[-1]
            if sufijo.isdigit():
                maximo = max(maximo, int(sufijo))
        return maximo

    # ========================================================================
    # NAVEGACIÓN Y SESIÓN
    # ========================================================================
    def mostrar_pantalla(self, nombre_pantalla):
        """Trae al frente la vista solicitada y ejecuta su gancho de entrada."""
        vista = self.pantallas.get(nombre_pantalla)
        if vista is None:
            print(f"[ERROR] La pantalla '{nombre_pantalla}' no está registrada.")
            return

        vista.tkraise()
        if hasattr(vista, "al_mostrar_pantalla"):
            vista.al_mostrar_pantalla()

    def cerrar_sesion(self):
        """Cierra la sesión activa y regresa a la pantalla de acceso."""
        self.usuario_actual = None
        self.mostrar_pantalla("PantallaLogin")

    # ========================================================================
    # MOTOR DE DETECCIÓN Y BENCHMARKING
    # ========================================================================
    def registrar_caso(self, texto_mensaje, categoria_declarada=None):
        """
        Analiza un mensaje con KMP y Boyer-Moore, registra el caso y devuelve
        el reporte que consume el panel del estudiante.

        :param texto_mensaje: Texto original escrito por el estudiante.
        :param categoria_declarada: Categoría opcional elegida en los chips.
        :return: Diccionario con el resultado de la detección y los tiempos.
        """
        texto_normalizado = normalizar_texto(texto_mensaje)

        mejor = None            # patrón de mayor prioridad detectado
        total_kmp_us = 0.0
        total_bm_us = 0.0

        for patron_info in self.patrones_cache:
            patron_normalizado = normalizar_texto(patron_info.get("patron", ""))
            if not patron_normalizado:
                continue

            # --- Medición de KMP ---
            inicio = time.perf_counter()
            posiciones_kmp = KMP.buscar(texto_normalizado, patron_normalizado)
            total_kmp_us += (time.perf_counter() - inicio) * 1e6

            # --- Medición de Boyer-Moore ---
            inicio = time.perf_counter()
            posiciones_bm = BoyerMoore.buscar(texto_normalizado, patron_normalizado)
            total_bm_us += (time.perf_counter() - inicio) * 1e6

            # Verificación cruzada: ambos algoritmos deben coincidir
            if posiciones_kmp != posiciones_bm:
                print(f"[ALERTA DE CONSISTENCIA] Discrepancia en el patrón "
                      f"'{patron_normalizado}': KMP={posiciones_kmp} BM={posiciones_bm}")

            if not posiciones_kmp:
                continue

            nivel = patron_info.get("nivel_alerta", patron_info.get("alerta", "Medio"))
            candidato = {
                "patron": patron_info.get("patron", ""),
                "categoria": patron_info.get("categoria", "General"),
                "alerta": nivel,
                "sugerencia": patron_info.get("sugerencia", "Derivar a tutoría."),
                "posiciones": posiciones_kmp,
                "prioridad": PRIORIDAD_ALERTA.get(nivel, 1),
            }

            # Se conserva el patrón de mayor nivel de alerta; ante empate,
            # el que aparece primero en el mensaje.
            if (mejor is None
                    or candidato["prioridad"] > mejor["prioridad"]
                    or (candidato["prioridad"] == mejor["prioridad"]
                        and candidato["posiciones"][0] < mejor["posiciones"][0])):
                mejor = candidato

        # --------------------------------------------------------------------
        # Construcción del caso
        # --------------------------------------------------------------------
        self._contador_casos += 1
        codigo = f"EPN-2026-{self._contador_casos:04d}"

        kmp_us = round(total_kmp_us, 2)
        bm_us = round(total_bm_us, 2)

        if abs(kmp_us - bm_us) < 0.01:
            ganador = "Empate técnico"
        else:
            ganador = "KMP" if kmp_us < bm_us else "Boyer-Moore"

        caso = {
            "id": codigo,
            "codigo": codigo,
            "estudiante": f"Anónimo-{self._contador_casos:04d}",
            "mensaje": texto_mensaje.strip(),
            "patron": mejor["patron"] if mejor else "",
            "categoria": mejor["categoria"] if mejor else (categoria_declarada or "Sin clasificar"),
            "alerta": mejor["alerta"] if mejor else "Bajo",
            "nivel": mejor["alerta"] if mejor else "Bajo",
            "sugerencia": mejor["sugerencia"] if mejor else "Revisión manual del mensaje.",
            "posiciones": mejor["posiciones"] if mejor else [],
            "categoria_declarada": categoria_declarada or "",
            "estado": "Pendiente",
            "kmp_us": kmp_us,
            "boyer_moore_us": bm_us,
            "fecha": time.strftime("%Y-%m-%d %H:%M"),
        }

        self.datos_alertas.append(caso)
        guardar_casos_en_disco(self.datos_alertas)

        # Refresco del tablero si ya fue instanciado
        dashboard = self.pantallas.get("DashboardCoordinador")
        if dashboard is not None and hasattr(dashboard, "actualizar_tabla"):
            try:
                dashboard.actualizar_tabla()
                dashboard.actualizar_kpis()
                dashboard.componente_benchmark.actualizar_banner()
            except Exception as e:
                print(f"[AVISO] No se pudo refrescar el tablero: {e}")

        return {
            "codigo": codigo,
            "detectado": mejor is not None,
            "patron": caso["patron"],
            "categoria": caso["categoria"],
            "alerta": caso["alerta"],
            "sugerencia": caso["sugerencia"],
            "posiciones": caso["posiciones"],
            "tiempos": {"kmp_us": kmp_us, "boyer_moore_us": bm_us},
            "ganador": ganador,
        }


if __name__ == "__main__":
    app = AppBienestarEPN()
    app.mainloop()