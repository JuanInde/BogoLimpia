import time
from typing import List, Optional, Dict
from src.domain.coordenada_bogota import CoordenadaBogota
from src.domain.reporte import Reporte
from src.domain.usuario import Usuario
from src.infrastructure.image_storage_repository import ImageStorageRepository
from src.infrastructure.storage_repository import StorageRepository


class ReporteService:
    """Servicio de aplicacion que coordina consultas, creacion y seguimiento de reportes."""

    def __init__(
        self,
        storage: StorageRepository,
        image_repo: ImageStorageRepository,
    ) -> None:
        self.__storage = storage
        self.__image_repo = image_repo

    def listar_todos(self) -> List[Reporte]:
        return self.__storage.obtener_reportes()

    def filtrar_reportes(self, busqueda: str = "", estado: str = "Todos", categoria: str = "Todas") -> List[Reporte]:
        q = busqueda.strip().lower()
        filtrados: List[Reporte] = []
        for r in self.listar_todos():
            coincide_texto = (
                not q
                or q in r.id.lower()
                or q in r.titulo.lower()
                or q in r.direccion.lower()
                or q in r.descripcion.lower()
            )
            coincide_estado = estado == "Todos" or r.estado == estado
            coincide_categoria = categoria == "Todas" or r.categoria == categoria
            if coincide_texto and coincide_estado and coincide_categoria:
                filtrados.append(r)
        return filtrados

    def verificar_posible_duplicado(self, lat: float, lng: float) -> Optional[Reporte]:
        coord = CoordenadaBogota(lat, lng)
        for r in self.listar_todos():
            if r.estado != "Cerrado" and r.coordenadas.distancia_metros_hasta(coord) < 60.0:
                return r
        return None

    def crear_reporte(
        self,
        usuario: Usuario,
        titulo: str,
        categoria: str,
        descripcion: str,
        direccion: str,
        lat: float,
        lng: float,
        foto_bytes: Optional[bytes] = None,
    ) -> Reporte:
        coord = CoordenadaBogota(lat, lng)
        existentes = self.listar_todos()
        reporte_id = f"BG-{1001 + len(existentes)}"

        nombre_foto: Optional[str] = None
        if foto_bytes:
            nombre_foto = f"{reporte_id}_{int(time.time() * 1000)}.webp"
            self.__image_repo.guardar_foto(nombre_foto, foto_bytes)

        nuevo = Reporte(
            reporte_id=reporte_id,
            titulo=titulo,
            categoria=categoria,
            descripcion=descripcion,
            direccion=direccion,
            coordenadas=coord,
            autor_id=usuario.id,
            autor_nombre=usuario.nombre,
            foto_archivo=nombre_foto,
        )
        self.__storage.guardar_reportes([nuevo] + existentes)
        return nuevo

    def actualizar_estado(
        self,
        usuario: Usuario,
        reporte_id: str,
        nuevo_estado: str,
        observacion: str,
    ) -> Reporte:
        reportes = self.listar_todos()
        for r in reportes:
            if r.id == reporte_id:
                r.actualizar_estado(usuario, nuevo_estado, observacion)
                self.__storage.guardar_reportes(reportes)
                return r
        raise ValueError("Reporte no encontrado.")

    def reemplazar_fotografia(
        self,
        usuario: Usuario,
        reporte_id: str,
        nueva_foto_bytes: Optional[bytes],
    ) -> Reporte:
        reportes = self.listar_todos()
        for r in reportes:
            if r.id == reporte_id:
                foto_anterior = r.foto_archivo
                if nueva_foto_bytes is None:
                    r.actualizar_fotografia(usuario, None)
                    self.__image_repo.eliminar_foto(foto_anterior)
                else:
                    nuevo_nombre = f"{reporte_id}_{int(time.time() * 1000)}.webp"
                    r.actualizar_fotografia(usuario, nuevo_nombre)
                    self.__image_repo.guardar_foto(nuevo_nombre, nueva_foto_bytes)
                    self.__image_repo.eliminar_foto(foto_anterior)
                self.__storage.guardar_reportes(reportes)
                return r
        raise ValueError("Reporte no encontrado.")

    def obtener_indicadores(self) -> Dict[str, int]:
        todos = self.listar_todos()
        return {
            "total": len(todos),
            "pendientes": sum(1 for r in todos if r.estado == "Pendiente"),
            "en_revision": sum(1 for r in todos if r.estado == "En revisión"),
            "en_atencion": sum(1 for r in todos if r.estado == "En atención"),
            "solucionados": sum(1 for r in todos if r.estado in ("Solucionado", "Cerrado")),
        }
