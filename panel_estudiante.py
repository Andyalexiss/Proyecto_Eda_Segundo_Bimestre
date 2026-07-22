# ============================================================================
# MÓDULO PANTALLA: PANEL DEL ESTUDIANTE (BUZÓN Y CARGA DE CASOS)
# ============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
from config import (
    AZUL_EPN, AZUL_HEADER, FONDO, DORADO_HOVER,
    BLANCO, BORDE, TEXTO, TEXTO_SEC, FILA_ALT, FUENTE
)


class PanelEstudiante(tk.Frame):
    PLACEHOLDER = ("Escribe aquí tu situación académica o personal. "
                   "Ejemplo: \"Estoy muy estresado, tengo demasiadas tareas y "
                   "no sé a quién acudir...\"")

    CATEGORIAS = ["Riesgo Académico", "Estrés", "Adaptación",
                  "Salud Mental", "Situación Económica"]

    def __init__(self, parent, controller):
        super().__init__(parent, bg=FONDO)
        self.controller = controller
        self.categoria_activa = None
        self.chips = {}

        # --------------------------------------------------------------------
        # 1. HEADER INSTITUCIONAL
        # --------------------------------------------------------------------
        header = tk.Frame(self, bg=AZUL_HEADER, height=64)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Frame(header, bg="#D4AF37", height=4).pack(fill=tk.X, side=tk.BOTTOM)

        tk.Label(header, text="🎓  ESCUELA POLITÉCNICA NACIONAL",
                 fg="white", bg=AZUL_HEADER,
                 font=(FUENTE, 13, "bold")).pack(side=tk.LEFT, padx=25)

        tk.Button(header, text="Cerrar Sesión  🚪", bg=TEXTO, fg="white", bd=0,
                  font=(FUENTE, 9, "bold"), cursor="hand2", padx=14, pady=6,
                  activebackground="#1A202C", activeforeground="white",
                  command=self.controller.cerrar_sesion).pack(side=tk.RIGHT, padx=25)

        self.lbl_usuario = tk.Label(header, text="", fg="#A0C4E8", bg=AZUL_HEADER, font=(FUENTE, 10))
        self.lbl_usuario.pack(side=tk.RIGHT, padx=10)

        # --------------------------------------------------------------------
        # 2. CUERPO PRINCIPAL
        # --------------------------------------------------------------------
        cuerpo = tk.Frame(self, bg=FONDO)
        cuerpo.pack(fill=tk.BOTH, expand=True, padx=50, pady=(20, 12))

        card = tk.Frame(cuerpo, bg=BLANCO, highlightbackground=BORDE, highlightthickness=1)
        card.pack(fill=tk.BOTH, expand=True)

        # Encabezado de la tarjeta
        header_card = tk.Frame(card, bg=BLANCO)
        header_card.pack(fill=tk.X, padx=28, pady=(20, 6))

        tk.Label(header_card, text="¿Cómo te sientes en este ciclo académico? Envía tu situación aquí:",
                 fg=AZUL_EPN, bg=BLANCO, font=(FUENTE, 14, "bold")).pack(side=tk.LEFT)

        # Badges informativos
        fila_badges = tk.Frame(card, bg=BLANCO)
        fila_badges.pack(anchor=tk.W, padx=28, pady=(6, 12))
        for texto_badge, bg, fg in (
                ("🔒 Mensaje cifrado", "#EBF4FF", AZUL_EPN),
                ("⚡ KMP + Boyer-Moore", "#FEF9E7", "#8A6D0B"),
                ("👤 Anonimizado", "#F0FFF4", "#22543D")):
            tk.Label(fila_badges, text=texto_badge, bg=bg, fg=fg,
                     font=(FUENTE, 9, "bold"), padx=12, pady=4).pack(side=tk.LEFT, padx=(0, 10))

        # ÁREA DE TEXTO
        self.txt_mensaje = tk.Text(card, font=(FUENTE, 11), bg=FILA_ALT,
                                   fg=TEXTO_SEC, height=7, relief="flat",
                                   wrap=tk.WORD, padx=12, pady=10,
                                   highlightbackground="#CBD5E1", highlightthickness=1)
        self.txt_mensaje.pack(fill=tk.BOTH, expand=True, padx=28)
        self.txt_mensaje.insert("1.0", self.PLACEHOLDER)
        self.txt_mensaje.bind("<FocusIn>", self._al_enfocar_texto)
        self.txt_mensaje.bind("<FocusOut>", self._al_salir_texto)

        # SELECCIÓN DE CATEGORÍA (CHIPS)
        tk.Label(card, text="Categoría de tu situación (opcional):", fg=TEXTO,
                 bg=BLANCO, font=(FUENTE, 9, "bold")).pack(anchor=tk.W, padx=28, pady=(12, 4))

        fila_chips = tk.Frame(card, bg=BLANCO)
        fila_chips.pack(anchor=tk.W, padx=28)
        for cat in self.CATEGORIAS:
            chip = tk.Button(fila_chips, text=cat, bg="#EDF2F7", fg=TEXTO,
                             font=(FUENTE, 9, "bold"), bd=0, cursor="hand2",
                             padx=14, pady=5, activebackground=DORADO_HOVER,
                             command=lambda c=cat: self._toggle_chip(c))
            chip.pack(side=tk.LEFT, padx=(0, 8))
            self.chips[cat] = chip

        # ACCIONES (BOTONES)
        fila_botones = tk.Frame(card, bg=BLANCO)
        fila_botones.pack(fill=tk.X, padx=28, pady=(16, 18))

        tk.Button(fila_botones, text="Limpiar", bg="#EDF2F7", fg=TEXTO, bd=0,
                  font=(FUENTE, 10, "bold"), cursor="hand2", padx=18, pady=8,
                  activebackground="#E2E8F0", command=self.limpiar_formulario).pack(side=tk.RIGHT, padx=(10, 0))

        btn_enviar = tk.Button(
            fila_botones, text="🚀 Enviar Mensaje a Tutoría Institucional",
            bg=AZUL_EPN, fg="white", bd=0, font=(FUENTE, 11, "bold"),
            cursor="hand2", padx=22, pady=8,
            activebackground=DORADO_HOVER, activeforeground=AZUL_EPN,
            command=self.procesar_mensaje)
        btn_enviar.pack(side=tk.RIGHT)
        btn_enviar.bind("<Enter>", lambda e: btn_enviar.config(bg=AZUL_HEADER))
        btn_enviar.bind("<Leave>", lambda e: btn_enviar.config(bg=AZUL_EPN))

        # --------------------------------------------------------------------
        # 3. CARDS INFORMATIVAS INFERIORES
        # --------------------------------------------------------------------
        fila_cards = tk.Frame(self, bg=FONDO)
        fila_cards.pack(fill=tk.X, padx=50, pady=(0, 20))
        infos = [
            ("🔐", "Privacidad garantizada", "Tu identidad se anonimiza antes de llegar al equipo de tutoría."),
            ("⏱️", "Respuesta en 24h", "Un tutor o consejero revisará tu caso en máximo un día hábil."),
            ("🤝", "Apoyo integral", "Acompañamiento académico, emocional y de bienestar estudiantil."),
        ]
        for i, (icono, titulo, detalle) in enumerate(infos):
            mini = tk.Frame(fila_cards, bg=BLANCO, highlightbackground=BORDE, highlightthickness=1)
            mini.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 12, 0))
            fila_cards.grid_columnconfigure(i, weight=1)
            tk.Label(mini, text=icono, bg=BLANCO, font=(FUENTE, 16)).pack(pady=(10, 0))
            tk.Label(mini, text=titulo, bg=BLANCO, fg=AZUL_EPN, font=(FUENTE, 10, "bold")).pack()
            tk.Label(mini, text=detalle, bg=BLANCO, fg=TEXTO_SEC, font=(FUENTE, 8),
                     wraplength=280, justify=tk.CENTER).pack(padx=14, pady=(2, 10))

    # ------------------------------------------------------------------------
    # MÉTODOS Y LÓGICA DE INTERACCIÓN
    # ------------------------------------------------------------------------
    def al_mostrar_pantalla(self):
        u = self.controller.usuario_actual
        if u:
            self.lbl_usuario.config(text=f"👤 {u.nombre_completo}  •  {u.rol}")

    def _al_enfocar_texto(self, _e):
        if self.txt_mensaje.get("1.0", tk.END).strip() == self.PLACEHOLDER:
            self.txt_mensaje.delete("1.0", tk.END)
            self.txt_mensaje.config(fg=TEXTO)

    def _al_salir_texto(self, _e):
        if not self.txt_mensaje.get("1.0", tk.END).strip():
            self.txt_mensaje.insert("1.0", self.PLACEHOLDER)
            self.txt_mensaje.config(fg=TEXTO_SEC)

    def _toggle_chip(self, categoria):
        if self.categoria_activa == categoria:
            self.categoria_activa = None
        else:
            self.categoria_activa = categoria
        for cat, chip in self.chips.items():
            if cat == self.categoria_activa:
                chip.config(bg=AZUL_EPN, fg="white")
            else:
                chip.config(bg="#EDF2F7", fg=TEXTO)

    def limpiar_formulario(self):
        self.txt_mensaje.delete("1.0", tk.END)
        self.txt_mensaje.insert("1.0", self.PLACEHOLDER)
        self.txt_mensaje.config(fg=TEXTO_SEC)
        self.categoria_activa = None
        for chip in self.chips.values():
            chip.config(bg="#EDF2F7", fg=TEXTO)
        self.focus_set()

    def procesar_mensaje(self):
        texto = self.txt_mensaje.get("1.0", tk.END).strip()
        if not texto or texto == self.PLACEHOLDER:
            messagebox.showwarning("Buzón Estudiantil EPN", "Escribe tu situación antes de enviar el mensaje.")
            return

        reporte = self.controller.registrar_caso(texto, self.categoria_activa)
        t = reporte["tiempos"]

        if reporte["detectado"]:
            resumen = (
                f"✅ Mensaje enviado a Tutoría Institucional\n"
                f"Código de caso: {reporte['codigo']}\n\n"
                f"— Análisis de Pattern Matching —\n"
                f"Patrón detectado:  \"{reporte['patron']}\"\n"
                f"Categoría:  {reporte['categoria']}\n"
                f"Nivel de alerta:  {reporte['alerta']}\n"
                f"Sugerencia:  {reporte['sugerencia']}\n\n"
                f"— Benchmark de CPU —\n"
                f"KMP:  {t['kmp_us']} µs   |   Boyer-Moore:  {t['boyer_moore_us']} µs\n"
                f"🏆 Algoritmo ganador:  {reporte['ganador']}")
        else:
            resumen = (
                f"✅ Mensaje enviado a Tutoría Institucional\n"
                f"Código de caso: {reporte['codigo']}\n\n"
                f"No se detectaron patrones de riesgo en tu mensaje.\n"
                f"Igualmente será revisado por el equipo de bienestar.\n\n"
                f"— Benchmark de CPU —\n"
                f"KMP:  {t['kmp_us']} µs   |   Boyer-Moore:  {t['boyer_moore_us']} µs\n"
                f"🏆 Algoritmo ganador:  {reporte['ganador']}")

        messagebox.showinfo("Buzón Estudiantil EPN", resumen)
        self.limpiar_formulario()