from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Optional, Dict, Any
from src.domain.coordenada_bogota import CoordenadaBogota
from src.domain.gestor_estados import GestorEstados
from src.domain.usuario import Usuario


@dataclass
class EntradaHistorial:
    fecha: str
    estado: str
    observacion: str
    autor: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


class Reporte:
    """Entidad principal del dominio que encapsula un reporte de punto critico de residuos."""

    CATEGORIAS_PERMITIDAS: List[str] = [
        "Residuos domésticos",
        "Escombros",
        "Muebles u objetos grandes",
        "Residuos vegetales",
        "Otros",
    ]

    def __init__(
        self,
        reporte_id: str,
        titulo: str,
        categoria: str,
        descripcion: str,
        direccion: str,
        coordenadas: CoordenadaBogota,
        autor_id: str,
        autor_nombre: str,
        estado: str = "Pendiente",
        fecha_creacion: Optional[str] = None,
        foto_archivo: Optional[str] = None,
        historial: Optional[List[EntradaHistorial]] = None,
    ) -> None:
        if not titulo.strip() or not descripcion.strip() or not direccion.strip():
            raise ValueError("Todos los campos descriptivos del reporte son obligatorios.")
        if categoria not in self.CATEGORIAS_PERMITIDAS:
            raise ValueError(f"Categoria de residuo no valida: {categoria}")

        self.__id: str = reporte_id
        self.__titulo: str = titulo.strip()
        self.__categoria: str = categoria
        self.__descripcion: str = descripcion.strip()
        self.__direccion: str = direccion.strip()
        self.__coordenadas: CoordenadaBogota = coordenadas
        self.__autor_id: str = autor_id
        self.__autor_nombre: str = autor_nombre
        self.__estado: str = estado
        self.__fecha_creacion: str = fecha_creacion or datetime.now().strftime("%d/%m/%Y")
        self.__foto_archivo: Optional[str] = foto_archivo
        self.__historial: List[EntradaHistorial] = historial or [
            EntradaHistorial(
                fecha=datetime.now().strftime("%d/%m/%Y %H:%M"),
                estado=self.__estado,
                observacion="Reporte registrado en la plataforma BogoLimpia.",
                autor=autor_nombre,
            )
        ]

    @property
    def id(self) -> str:
        return self.__id

    @property
    def titulo(self) -> str:
        return self.__titulo

    @property
    def categoria(self) -> str:
        return self.__categoria

    @property
    def descripcion(self) -> str:
        return self.__descripcion

    @property
    def direccion(self) -> str:
        return self.__direccion

    @property
    def coordenadas(self) -> CoordenadaBogota:
        return self.__coordenadas

    @property
    def autor_id(self) -> str:
        return self.__autor_id

    @property
    def autor_nombre(self) -> str:
        return self.__autor_nombre

    @property
    def estado(self) -> str:
        return self.__estado

    @property
    def fecha_creacion(self) -> str:
        return self.__fecha_creacion

    @property
    def foto_archivo(self) -> Optional[str]:
        return self.__foto_archivo

    @property
    def historial(self) -> List[EntradaHistorial]:
        return list(self.__historial)

    def actualizar_estado(self, usuario: Usuario, nuevo_estado: str, observacion: str) -> None:
        if not usuario.puede_gestionar_estados():
            raise PermissionError("Acceso denegado: solo el perfil Administrador puede cambiar estados.")
        if not GestorEstados.es_transicion_valida(self.__estado, nuevo_estado):
            raise ValueError(f"Transicion no permitida de '{self.__estado}' hacia '{nuevo_estado}'.")
        obs_limpia = observacion.strip()
        if not obs_limpia:
            raise ValueError("Debe registrar una observacion administrativa para documentar el cambio.")

        self.__estado = nuevo_estado
        self.__historial.append(
            EntradaHistorial(
                fecha=datetime.now().strftime("%d/%m/%Y %H:%M"),
                estado=nuevo_estado,
                observacion=obs_limpia,
                autor=usuario.nombre,
            )
        )

    def actualizar_fotografia(self, usuario: Usuario, nuevo_archivo: Optional[str]) -> None:
        if not usuario.puede_editar_fotografia(self.__autor_id):
            raise PermissionError("No tiene permisos para modificar la fotografia de este reporte.")
        self.__foto_archivo = nuevo_archivo

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.__id,
            "titulo": self.__titulo,
            "categoria": self.__categoria,
            "descripcion": self.__descripcion,
            "direccion": self.__direccion,
            "coordenadas": self.__coordenadas.to_dict(),
            "autor_id": self.__autor_id,
            "autor_nombre": self.__autor_nombre,
            "estado": self.__estado,
            "fecha_creacion": self.__fecha_creacion,
            "foto_archivo": self.__foto_archivo,
            "historial": [h.to_dict() for h in self.__historial],
            "transiciones_permitidas": GestorEstados.obtener_transiciones_permitidas(self.__estado),
        }
