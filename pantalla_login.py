# ============================================================================
# MÓDULO PANTALLA: LOGIN Y CONTROL DE ACCESO INSTITUCIONAL
# ============================================================================

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from config import (
    AZUL_EPN, AZUL_HEADER, FONDO, DORADO, DORADO_HOVER,
    BLANCO, BORDE, TEXTO, TEXTO_SEC, FILA_ALT, FUENTE
)


class PantallaLogin(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=FONDO)
        self.controller = controller

        # Tarjeta contenedora central
        card = tk.Frame(self, bg=BLANCO, highlightbackground=BORDE, highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=460, height=600)

        # Línea superior dorada institucional
        tk.Frame(card, bg=DORADO, height=5).pack(fill=tk.X, side=tk.TOP)

        # --------------------------------------------------------------------
        # 1. LOGO INSTITUCIONAL EPN
        # --------------------------------------------------------------------
        try:
            img_original = Image.open("logo_epn.png")
            img_resized = img_original.resize((85, 85), Image.Resampling.LANCZOS)
            # Guardamos la referencia para evitar que el Recolector de Basura de Python la elimine
            self.logo_img = ImageTk.PhotoImage(img_resized)

            lbl_logo = tk.Label(card, image=self.logo_img, bg=BLANCO)
            lbl_logo.pack(pady=(20, 6))
        except Exception:
            # Respaldo visual con emoji si no se encuentra logo_epn.png en la raíz
            lbl_logo = tk.Label(card, text="🛡️", bg=BLANCO, font=(FUENTE, 34))
            lbl_logo.pack(pady=(20, 6))

        tk.Label(card, text="ESCUELA POLITÉCNICA NACIONAL", fg=AZUL_EPN,
                 bg=BLANCO, font=(FUENTE, 15, "bold")).pack()
        tk.Label(card, text="Sistema de Detección Temprana y Analítica de Bienestar",
                 fg=TEXTO_SEC, bg=BLANCO, font=(FUENTE, 10)).pack(pady=(2, 18))

        # --------------------------------------------------------------------
        # 2. CAMPOS DEL FORMULARIO
        # --------------------------------------------------------------------
        # Campo: Usuario / Correo
        tk.Label(card, text="Usuario / Correo Institucional", fg=TEXTO,
                 bg=BLANCO, font=(FUENTE, 9, "bold")).pack(anchor=tk.W, padx=45)
        self.ent_usuario = tk.Entry(card, font=(FUENTE, 11), bg=FILA_ALT,
                                    fg=TEXTO, relief="flat",
                                    highlightbackground="#CBD5E1",
                                    highlightthickness=1)
        self.ent_usuario.pack(fill=tk.X, padx=45, ipady=7, pady=(3, 12))
        self.ent_usuario.insert(0, "usuario@epn.edu.ec")
        self.ent_usuario.bind("<FocusIn>", self._limpiar_placeholder_usuario)
        self.ent_usuario.bind("<FocusOut>", self._restaurar_placeholder_usuario)

        # Campo: Contraseña
        tk.Label(card, text="Contraseña Institucional", fg=TEXTO, bg=BLANCO,
                 font=(FUENTE, 9, "bold")).pack(anchor=tk.W, padx=45)
        self.ent_password = tk.Entry(card, font=(FUENTE, 11), bg=FILA_ALT,
                                     fg=TEXTO, show="•", relief="flat",
                                     highlightbackground="#CBD5E1",
                                     highlightthickness=1)
        self.ent_password.pack(fill=tk.X, padx=45, ipady=7, pady=(3, 12))

        # Selector: Perfil de acceso
        tk.Label(card, text="Perfil de Acceso", fg=TEXTO, bg=BLANCO,
                 font=(FUENTE, 9, "bold")).pack(anchor=tk.W, padx=45)
        self.cmb_rol = ttk.Combobox(
            card, state="readonly", font=(FUENTE, 10),
            values=["Coordinador de Bienestar / Tutor", "Estudiante del Campus"])
        self.cmb_rol.pack(fill=tk.X, padx=45, ipady=5, pady=(3, 6))
        self.cmb_rol.set("Estudiante del Campus")

        # --------------------------------------------------------------------
        # 3. BOTÓN DE ACCIÓN Y ENTER BINDING
        # --------------------------------------------------------------------
        self.btn_login = tk.Button(
            card, text="➜  Iniciar Sesión Seguro", bg=AZUL_EPN, fg="white",
            font=(FUENTE, 11, "bold"), bd=0, cursor="hand2",
            activebackground=DORADO_HOVER, activeforeground=AZUL_EPN,
            command=self.validar_credenciales)
        self.btn_login.pack(fill=tk.X, padx=45, pady=(18, 0), ipady=10)
        self.btn_login.bind("<Enter>", lambda e: self.btn_login.config(bg=AZUL_HEADER))
        self.btn_login.bind("<Leave>", lambda e: self.btn_login.config(bg=AZUL_EPN))

        tk.Label(card, text="🔒 Conexión cifrada • Escuela Politécnica Nacional © 2026",
                 fg=TEXTO_SEC, bg=BLANCO, font=(FUENTE, 8)).pack(side=tk.BOTTOM, pady=16)

        # Disparar validación al presionar la tecla ENTER en el campo contraseña
        self.ent_password.bind("<Return>", lambda e: self.validar_credenciales())

    # ------------------------------------------------------------------------
    # MÉTODOS Y MANEJO DE EVENTOS
    # ------------------------------------------------------------------------
    def _limpiar_placeholder_usuario(self, _evento):
        if self.ent_usuario.get() == "usuario@epn.edu.ec":
            self.ent_usuario.delete(0, tk.END)

    def _restaurar_placeholder_usuario(self, _evento):
        if not self.ent_usuario.get().strip():
            self.ent_usuario.insert(0, "usuario@epn.edu.ec")

    def al_mostrar_pantalla(self):
        """Limpia la contraseña y coloca el foco listo para escribir."""
        self.ent_password.delete(0, tk.END)
        self.ent_usuario.focus_set()

    def validar_credenciales(self):
        """Autentica al usuario contra la base cifrada SHA-256 y verifica su rol."""
        username = self.ent_usuario.get().strip().lower()
        clave = self.ent_password.get()
        rol_declarado = self.cmb_rol.get()

        if not username or username == "usuario@epn.edu.ec" or not clave:
            messagebox.showwarning("Control de Acceso EPN", "Complete todos los campos de credenciales requeridos.")
            return

        usuario_obj = self.controller.base_usuarios.get(username)

        # 1. Verificar existencia y contraseña SHA-256
        if usuario_obj is None or not usuario_obj.verificar_credenciales(clave):
            messagebox.showerror("Error de Autenticación", "Usuario o contraseña institucional incorrectos.")
            return

        # 2. Verificar correspondencia de perfil
        es_coordinador_sel = "Coordinador" in rol_declarado or "Tutor" in rol_declarado
        if es_coordinador_sel and not usuario_obj.es_coordinador:
            messagebox.showerror(
                "Error de Autenticación",
                f"El usuario no posee el perfil '{rol_declarado}'.\n"
                f"Seleccione el perfil correcto e intente nuevamente.")
            return

        if not es_coordinador_sel and not usuario_obj.es_estudiante:
            messagebox.showerror(
                "Error de Autenticación",
                f"El usuario no posee el perfil '{rol_declarado}'.\n"
                f"Seleccione el perfil correcto e intente nuevamente.")
            return

        # 3. Establecer sesión y redirigir a la pantalla correspondiente
        self.controller.usuario_actual = usuario_obj
        if usuario_obj.es_coordinador:
            self.controller.mostrar_pantalla("DashboardCoordinador")
        else:
            self.controller.mostrar_pantalla("PanelEstudiante")