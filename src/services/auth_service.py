import time
from typing import Optional
from src.domain.usuario import Usuario, Ciudadano
from src.infrastructure.storage_repository import StorageRepository


class AuthService:
    """Servicio de aplicacion para autenticacion y registro de usuarios."""

    def __init__(self, storage: StorageRepository) -> None:
        self.__storage = storage

    def iniciar_sesion(self, correo: str, password: str) -> Usuario:
        usuarios = self.__storage.obtener_usuarios()
        for u in usuarios:
            if u.validar_credenciales(correo, password):
                return u
        raise ValueError("Correo electronico o contrasena incorrectos.")

    def registrar_ciudadano(self, nombre: str, correo: str, password: str) -> Usuario:
        if not nombre.strip() or not correo.strip():
            raise ValueError("Debe completar el nombre y el correo electronico.")
        if len(password) < 8:
            raise ValueError("La contrasena debe tener al menos 8 caracteres.")

        usuarios = self.__storage.obtener_usuarios()
        correo_norm = correo.strip().lower()
        if any(u.correo == correo_norm for u in usuarios):
            raise ValueError("El correo electronico ya se encuentra registrado.")

        nuevo = Ciudadano(f"usr-{int(time.time() * 1000)}", nombre, correo_norm, password)
        usuarios.append(nuevo)
        self.__storage.guardar_usuarios(usuarios)
        return nuevo

    def buscar_por_id(self, user_id: Optional[str]) -> Optional[Usuario]:
        if not user_id:
            return None
        for u in self.__storage.obtener_usuarios():
            if u.id == user_id:
                return u
        return None
