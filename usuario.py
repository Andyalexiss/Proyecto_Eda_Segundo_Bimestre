# usuario.py
# Entidad de Usuario con encapsulamiento seguro para el sistema EPN

class Usuario:
    def __init__(self, username, password, nombre_completo, rol):
        self.username = username
        self.__password = password  # Atributo privado
        self.nombre_completo = nombre_completo
        self.rol = rol

    def verificar_credenciales(self, password_ingresada):
        """Valida si la contraseña provista coincide con el registro encapsulado."""
        return self.__password == password_ingresada