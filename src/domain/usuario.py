from abc import ABC, abstractmethod
from typing import Dict, Any


class Usuario(ABC):
    """Clase base abstracta que representa un actor autenticado en BogoLimpia."""

    def __init__(self, user_id: str, nombre: str, correo: str, password: str) -> None:
        self.__id: str = user_id
        self.__nombre: str = nombre.strip()
        self.__correo: str = correo.strip().lower()
        self.__password: str = password

    @property
    def id(self) -> str:
        return self.__id

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def correo(self) -> str:
        return self.__correo

    @property
    @abstractmethod
    def rol(self) -> str:
        pass

    def validar_credenciales(self, correo: str, password: str) -> bool:
        return self.__correo == correo.strip().lower() and self.__password == password

    @abstractmethod
    def puede_gestionar_estados(self) -> bool:
        pass

    @abstractmethod
    def puede_editar_fotografia(self, autor_reporte_id: str) -> bool:
        pass

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.__id,
            "nombre": self.__nombre,
            "correo": self.__correo,
            "password": self.__password,
            "rol": self.rol,
        }


class Ciudadano(Usuario):
    """Subclase que modela al ciudadano reportante con permisos sobre sus propias evidencias."""

    @property
    def rol(self) -> str:
        return "ciudadano"

    def puede_gestionar_estados(self) -> bool:
        return False

    def puede_editar_fotografia(self, autor_reporte_id: str) -> bool:
        return self.id == autor_reporte_id


class Administrador(Usuario):
    """Subclase con privilegios administrativos de seguimiento y auditoria."""

    @property
    def rol(self) -> str:
        return "administrador"

    def puede_gestionar_estados(self) -> bool:
        return True

    def puede_editar_fotografia(self, autor_reporte_id: str) -> bool:
        return True
