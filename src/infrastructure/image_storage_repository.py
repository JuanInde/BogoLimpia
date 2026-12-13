import os
from typing import Optional


class ImageStorageRepository:
    """Repositorio encargado de almacenar y eliminar evidencias fotograficas procesadas en disco."""

    def __init__(self, upload_dir: str = "data/uploads") -> None:
        self.__upload_dir = upload_dir
        os.makedirs(self.__upload_dir, exist_ok=True)

    @property
    def upload_dir(self) -> str:
        return self.__upload_dir

    def guardar_foto(self, nombre_archivo: str, contenido: bytes) -> str:
        ruta = os.path.join(self.__upload_dir, nombre_archivo)
        with open(ruta, "wb") as f:
            f.write(contenido)
        return nombre_archivo

    def eliminar_foto(self, nombre_archivo: Optional[str]) -> None:
        if not nombre_archivo:
            return
        ruta = os.path.join(self.__upload_dir, nombre_archivo)
        if os.path.exists(ruta):
            os.remove(ruta)
