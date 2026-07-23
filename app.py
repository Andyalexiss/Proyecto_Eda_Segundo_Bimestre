# ============================================================================
# MÓDULO PRINCIPAL DE LA APLICACIÓN (APP.PY)
# ============================================================================

import tkinter as tk
from config import (
    FONDO, TITULO_SISTEMA,
    VENTANA_ANCHO, VENTANA_ALTO,
    VENTANA_MIN_ANCHO, VENTANA_MIN_ALTO
)

# Importación de las pantallas y clases del sistema
from pantalla_login import PantallaLogin
from panel_estudiante import PanelEstudiante
from dashboard_coordinador import DashboardCoordinador
from usuario import Usuario
from data_manager import cargar_patrones
from benchmarking import ejecutar_benchmark


# ============================================================================
# CLASE PRINCIPAL DEL SISTEMA
# ============================================================================
class AppBienestarEPN(tk.Tk):
    """
    Controlador central de la aplicación. Administra la ventana raíz (tk.Tk),
    la sesión del usuario actual, el estado global de alertas y la navegación de vistas.
    """

    def __init__(self):
        super().__init__()

        self.title(TITULO_SISTEMA)
        self.geometry(f"{VENTANA_ANCHO}x{VENTANA_ALTO}")
        self.minsize(VENTANA_MIN_ANCHO, VENTANA_MIN_ALTO)
        self.configure(bg=FONDO)

        # ---------------------------------------------------------------------
        # 1. ESTADO GLOBAL Y BASE DE DATOS EN MEMORIA
        # ---------------------------------------------------------------------
        self.usuario_actual = None
        self.patrones_cache = cargar_patrones()

        # Base de usuarios institucionales de prueba con credenciales seguras (SHA-256)
        self.base_usuarios = {
            "fernanda.vasquez@epn.edu.ec": Usuario(
                username="fernanda.vasquez@epn.edu.ec",
                password="admin123",  # Se hashea automáticamente con SHA-256
                nombre_completo="Fernanda Vásquez",
                rol="Coordinador de Bienestar"
            ),
            "estudiante@epn.edu.ec": Usuario(
                username="estudiante@epn.edu.ec",
                password="user123",
                nombre_completo="Andy Cabrera",
                rol="Estudiante"
            )
        }

        # Simulación inicial de alertas registradas en el sistema (con métricas de benchmark incluidas)
        self.datos_alertas = [
            {
                "codigo": "EPN-4817",
                "estudiante": "García Morales, A.",
                "mensaje": "Me siento muy abrumado, la carga de algoritmos es inmensa y me da miedo perder el semestre",
                "patron": "abrumado",
                "categoria": "Riesgo Académico",
                "alerta": "Alto",
                "estado": "Pendiente",
                "kmp_us": 145.2,
                "boyer_moore_us": 42.1
            },
            {
                "codigo": "EPN-9921",
                "estudiante": "Pérez Gómez, J.",
                "mensaje": "No puedo dormir bien y tengo ataques de ansiedad por los proyectos finales",
                "patron": "ansiedad",
                "categoria": "Salud Mental",
                "alerta": "Medio",
                "estado": "En Revisión",
                "kmp_us": 132.8,
                "boyer_moore_us": 38.4
            }
        ]

        # ---------------------------------------------------------------------
        # 2. CONTENEDOR DE VISTAS (LAYOUT DE PANTALLAS MÚLTIPLES)
        # ---------------------------------------------------------------------
        container = tk.Frame(self, bg=FONDO)
        container.pack(fill=tk.BOTH, expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        # Instanciar y registrar las tres vistas principales del proyecto
        for F in (PantallaLogin, PanelEstudiante, DashboardCoordinador):
            nombre_clase = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[nombre_clase] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        # Iniciar mostrando la pantalla de inicio de sesión
        self.mostrar_pantalla("PantallaLogin")

    # -------------------------------------------------------------------------
    # MÉTODOS DE CONTROL Y NAVEGACIÓN
    # -------------------------------------------------------------------------
    def mostrar_pantalla(self, nombre_pantalla):
        """Trae al frente la vista solicitada y ejecuta su método de actualización."""
        frame = self.frames.get(nombre_pantalla)
        if frame:
            if hasattr(frame, "al_mostrar_pantalla"):
                frame.al_mostrar_pantalla()
            frame.tkraise()
        else:
            print(f"Error: No se encontró la pantalla '{nombre_pantalla}'.")

    def cerrar_sesion(self):
        """Limpia la sesión activa y retorna al usuario a la pantalla de login."""
        self.usuario_actual = None
        self.mostrar_pantalla("PantallaLogin")

    def registrar_caso(self, mensaje, categoria_manual=None):
        """
        Procesa un mensaje enviado por el estudiante, ejecuta el benchmark algorítmico
        (KMP vs Boyer-Moore) y registra la alerta en el sistema del coordinador.
        """
        # Ejecutar benchmarking y búsqueda con KMP / Boyer-Moore
        resultado_bench = ejecutar_benchmark(mensaje)

        # Determinar categoría final (prioriza la seleccionada por el estudiante si existe)
        categoria_final = categoria_manual if categoria_manual else resultado_bench.get("categoria", "Riesgo Académico")

        # Extraer de forma segura los tiempos del benchmark para las gráficas y exportación
        tiempos = resultado_bench.get("tiempos", {"kmp_us": 0.0, "boyer_moore_us": 0.0})

        nuevo_caso = {
            "codigo": f"EPN-{len(self.datos_alertas) + 1000}",
            "estudiante": self.usuario_actual.nombre_completo if self.usuario_actual else "Estudiante EPN",
            "mensaje": mensaje,
            "patron": resultado_bench.get("patron", "Ninguno"),
            "categoria": categoria_final,
            "alerta": resultado_bench.get("alerta", "Bajo"),
            "estado": "Pendiente",
            "kmp_us": tiempos.get("kmp_us", 0.0),
            "boyer_moore_us": tiempos.get("boyer_moore_us", 0.0)
        }

        # Agregar a la lista global de alertas
        self.datos_alertas.append(nuevo_caso)

        # Retorna el diccionario completo con analítica y tiempos
        return {
            "codigo": nuevo_caso["codigo"],
            "detectado": resultado_bench.get("detectado", False),
            "patron": nuevo_caso["patron"],
            "categoria": nuevo_caso["categoria"],
            "alerta": nuevo_caso["alerta"],
            "sugerencia": resultado_bench.get("sugerencia", "Sin acción requerida."),
            "ganador": resultado_bench.get("ganador", "KMP"),
            "tiempos": tiempos
        }


if __name__ == "__main__":
    app = AppBienestarEPN()
    app.mainloop()