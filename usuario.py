# ============================================================================
# MÓDULO DE MODELO DE USUARIO (USUARIO.PY)
# ============================================================================

import hashlib


class Usuario:
    """
    Representa a un usuario del sistema (Estudiante o Coordinador/Tutor).
    Maneja credenciales cifradas con SHA-256 y atributos del perfil institucional.
    """

    def __init__(self, username, password, nombre_completo, rol):
        self.username = username.strip().lower()
        self.nombre_completo = nombre_completo.strip()
        self.rol = rol.strip()
        # Almacenamiento seguro usando hash SHA-256
        self._password_hash = self._generar_hash(password)

    def _generar_hash(self, texto):
        """Genera el digest SHA-256 de una contraseña."""
        return hashlib.sha256(texto.encode('utf-8')).hexdigest()

    def verificar_credenciales(self, clave_ingresada):
        """
        Compara la clave ingresada en el login contra el hash almacenado.
        Devuelve True si coinciden, False en caso contrario.
        """
        if not clave_ingresada:
            return False
        return self._generar_hash(clave_ingresada) == self._password_hash

    @property
    def es_coordinador(self):
        """Devuelve True si el usuario tiene rol de Coordinador o Tutor."""
        return "coordinador" in self.rol.lower() or "tutor" in self.rol.lower()

    @property
    def es_estudiante(self):
        """Devuelve True si el usuario tiene rol de Estudiante."""
        return "estudiante" in self.rol.lower()

    def a_dict(self):
        """Retorna una representación serializable del usuario (sin datos sensibles)."""
        return {
            "username": self.username,
            "nombre_completo": self.nombre_completo,
            "rol": self.rol
        }

    def __repr__(self):
        return f"<Usuario: {self.username} | Rol: {self.rol}>"