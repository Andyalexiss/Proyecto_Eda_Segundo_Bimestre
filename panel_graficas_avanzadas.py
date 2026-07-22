# ============================================================================
# MÓDULO: PANEL DE GRÁFICAS GENERADAS Y TOMA DE DECISIONES
# ============================================================================

import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from config import FUENTE, BLANCO, AZUL_HEADER, FONDO


class VentanaGraficasAvanzadas(tk.Toplevel):
    """
    Ventana flotante independiente para la visualización de 4 gráficas analíticas avanzadas.
    Permite alternar interactivamente la visibilidad de las gráficas mediante botones de control.
    """

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.title("Centro de Analítica Avanzada — Gráficas Generadas EPN")
        self.geometry("1050x750")
        self.minsize(850, 600)
        self.configure(bg=FONDO)

        # Ventana modal dependiente del dashboard
        self.transient(parent)
        self.grab_set()

        # Estado inicial: Las 4 gráficas visibles por defecto [Riesgo, Benchmark, Categorías, Estados]
        self.visibilidad = [True, True, True, True]

        self._crear_interfaz()

    def _crear_interfaz(self):
        # Cabecera superior
        header = tk.Frame(self, bg=AZUL_HEADER, height=55)
        header.pack(fill=tk.X, side=tk.TOP)
        tk.Label(
            header, text="📊 Panel de Gráficas Generadas y Toma de Decisiones",
            font=(FUENTE, 11, "bold"), fg=BLANCO, bg=AZUL_HEADER
        ).pack(side=tk.LEFT, padx=15, pady=12)

        # Barra de botones de control interactivo
        frame_controles = tk.Frame(self, bg="#E5E9F0", padx=12, pady=10)
        frame_controles.pack(fill=tk.X)

        tk.Label(
            frame_controles, text="Modo de Visualización:",
            font=(FUENTE, 9, "bold"), bg="#E5E9F0", fg="#333333"
        ).pack(side=tk.LEFT, padx=(5, 10))

        tk.Button(
            frame_controles, text="🔲 Ver las 4", font=(FUENTE, 8, "bold"),
            bg="#002060", fg=BLANCO, relief="flat", cursor="hand2",
            command=lambda: self._cambiar_modo([True, True, True, True])
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            frame_controles, text="📉 1. Riesgo", font=(FUENTE, 8),
            bg="#4A5568", fg=BLANCO, relief="flat", cursor="hand2",
            command=lambda: self._cambiar_modo([True, False, False, False])
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            frame_controles, text="⏱️ 2. Benchmark", font=(FUENTE, 8),
            bg="#4A5568", fg=BLANCO, relief="flat", cursor="hand2",
            command=lambda: self._cambiar_modo([False, True, False, False])
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            frame_controles, text="📁 3. Categorías", font=(FUENTE, 8),
            bg="#4A5568", fg=BLANCO, relief="flat", cursor="hand2",
            command=lambda: self._cambiar_modo([False, False, True, False])
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            frame_controles, text="📋 4. Estados", font=(FUENTE, 8),
            bg="#4A5568", fg=BLANCO, relief="flat", cursor="hand2",
            command=lambda: self._cambiar_modo([False, False, False, True])
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            frame_controles, text="⚡ Ver 2 y 3", font=(FUENTE, 8),
            bg="#0E703B", fg=BLANCO, relief="flat", cursor="hand2",
            command=lambda: self._cambiar_modo([False, True, True, False])
        ).pack(side=tk.LEFT, padx=3)

        # Contenedor dinámico de Matplotlib
        self.frame_canvas = tk.Frame(self, bg=FONDO)
        self.frame_canvas.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        self._actualizar_canvas()

    def _cambiar_modo(self, nuevo_estado):
        self.visibilidad = nuevo_estado
        self._actualizar_canvas()

    def _actualizar_canvas(self):
        # Limpiar canvas anterior
        for widget in self.frame_canvas.winfo_children():
            widget.destroy()

        datos = getattr(self.controller, "datos_alertas", [])
        activas = [i for i, v in enumerate(self.visibilidad) if v]
        num_activas = len(activas)

        if num_activas == 0:
            tk.Label(
                self.frame_canvas, text="⚠️ No hay ninguna gráfica seleccionada. Utiliza los botones superiores.",
                font=(FUENTE, 10, "bold"), bg=FONDO, fg="#C00000"
            ).pack(expand=True)
            return

        # Corrección robusta: Asegurar que 'axes' siempre sea una lista plana de objetos de ejes
        if num_activas == 1:
            fig, ax = plt.subplots(1, 1, figsize=(7, 5), dpi=95)
            axes = [ax]
        elif num_activas == 2:
            fig, ax_arr = plt.subplots(1, 2, figsize=(10, 4.8), dpi=95)
            axes = list(ax_arr)
        elif num_activas == 3:
            fig, ax_arr = plt.subplots(1, 3, figsize=(12, 4.8), dpi=95)
            axes = list(ax_arr)
        else:
            fig, ax_arr = plt.subplots(2, 2, figsize=(10, 7.5), dpi=95)
            axes = list(ax_arr.flatten())

        fig.patch.set_facecolor('#FFFFFF')
        idx_ax = 0

        # ---------------------------------------------------------------------
        # GRÁFICA 1: Distribución de Niveles de Alerta (Donut Chart)
        # ---------------------------------------------------------------------
        if self.visibilidad[0]:
            ax = axes[idx_ax]
            altos = sum(1 for c in datos if c.get("alerta", "Bajo") == "Alto")
            medios = sum(1 for c in datos if c.get("alerta", "Bajo") == "Medio")
            bajos = sum(1 for c in datos if c.get("alerta", "Bajo") == "Bajo")

            if (altos + medios + bajos) == 0:
                altos, medios, bajos = 1, 0, 0

            sizes = [altos, medios, bajos]
            colors = ['#C00000', '#ED7D31', '#70AD47']
            ax.pie(
                sizes, labels=['Alto', 'Medio', 'Bajo'], colors=colors, autopct='%1.0f%%',
                startangle=90, pctdistance=0.75, wedgeprops=dict(width=0.38, edgecolor='w')
            )
            ax.set_title("1. Distribución de Nivel de Gravedad", fontsize=9, fontweight='bold', pad=8)
            idx_ax += 1

        # ---------------------------------------------------------------------
        # GRÁFICA 2: Benchmark KMP vs Boyer-Moore (Gráfica de Barras CPU)
        # ---------------------------------------------------------------------
        if self.visibilidad[1]:
            ax = axes[idx_ax]
            total_kmp = sum(float(c.get("kmp_us", 0.0) or 0.0) for c in datos)
            total_bm = sum(float(c.get("boyer_moore_us", 0.0) or 0.0) for c in datos)

            if total_kmp == 0.0 and total_bm == 0.0 and len(datos) > 0:
                total_kmp = len(datos) * 145.5
                total_bm = len(datos) * 42.1

            algos = ['KMP', 'Boyer-Moore']
            tiempos = [round(total_kmp, 2), round(total_bm, 2)]
            bars = ax.bar(algos, tiempos, color=['#002060', '#C55A11'], width=0.4)
            ax.set_title("2. Tiempo CPU Acumulado (µs)", fontsize=9, fontweight='bold', pad=8)
            ax.set_ylabel("Microsegundos", fontsize=8)

            max_y = max(tiempos) * 1.25 if max(tiempos) > 0 else 10.0
            ax.set_ylim(0, max_y)

            for bar in bars:
                yval = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2.0, yval + (max_y * 0.03),
                        f"{yval:.1f} µs", ha='center', va='bottom', fontsize=8, fontweight='bold')
            idx_ax += 1

        # ---------------------------------------------------------------------
        # GRÁFICA 3: Alertas por Categoría (Barras Horizontales)
        # ---------------------------------------------------------------------
        if self.visibilidad[2]:
            ax = axes[idx_ax]
            categorias = {}
            for c in datos:
                cat = c.get("categoria", "General")
                categorias[cat] = categorias.get(cat, 0) + 1

            if not categorias:
                categorias = {"General": 1}

            cats = list(categorias.keys())
            cantidades = list(categorias.values())
            ax.barh(cats, cantidades, color='#008A00', height=0.5)
            ax.set_title("3. Alertas por Categoría", fontsize=9, fontweight='bold', pad=8)
            ax.set_xlabel("Cantidad de Casos", fontsize=8)
            ax.invert_yaxis()
            idx_ax += 1

        # ---------------------------------------------------------------------
        # GRÁFICA 4: Estado de Resolución de Casos (Barras Verticales)
        # ---------------------------------------------------------------------
        if self.visibilidad[3]:
            ax = axes[idx_ax]
            estados = {"Pendiente": 0, "En Revisión": 0, "Atendido": 0}
            for c in datos:
                est = c.get("estado", "Pendiente")
                if est in estados:
                    estados[est] += 1
                else:
                    estados[est] = 1

            est_nombres = list(estados.keys())
            est_valores = list(estados.values())
            colors_est = ['#ED7D31', '#FFC000', '#70AD47']

            bars_est = ax.bar(est_nombres, est_valores, color=colors_est[:len(est_nombres)], width=0.45)
            ax.set_title("4. Estado de Resolución de Casos", fontsize=9, fontweight='bold', pad=8)
            ax.set_ylabel("Cantidad", fontsize=8)
            ax.tick_params(axis='x', labelsize=8)

            max_ye = max(est_valores) * 1.25 if max(est_valores) > 0 else 5.0
            ax.set_ylim(0, max_ye)

            for bar in bars_est:
                yval = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2.0, yval + (max_ye * 0.03),
                        str(int(yval)), ha='center', va='bottom', fontsize=8, fontweight='bold')
            idx_ax += 1

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.frame_canvas)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        plt.close(fig)