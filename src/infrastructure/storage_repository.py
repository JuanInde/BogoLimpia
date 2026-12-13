import json
import os
from typing import List, Dict, Any
from src.domain.coordenada_bogota import CoordenadaBogota
from src.domain.reporte import Reporte, EntradaHistorial
from src.domain.usuario import Usuario, Ciudadano, Administrador


class StorageRepository:
    """Repositorio encargado de la persistencia estructurada en archivo JSON local."""

    def __init__(self, db_path: str = "data/bogolimpia_db.json") -> None:
        self.__db_path = db_path
        os.makedirs(os.path.dirname(self.__db_path), exist_ok=True)
        self.__inicializar_semilla()

    def __inicializar_semilla(self) -> None:
        if os.path.exists(self.__db_path):
            return

        usuarios_demo: List[Usuario] = [
            Administrador("usr-admin", "Administrador", "admin@bogolimpia.test", "Admin123*"),
            Ciudadano("usr-maria", "Maria Rodriguez", "maria@bogolimpia.test", "Ciudadano123*"),
        ]

        reportes_demo: List[Reporte] = [
            Reporte(
                reporte_id="BG-1001",
                titulo="Residuos junto al parque",
                categoria="Residuos domésticos",
                descripcion="Se observa acumulacion de bolsas y residuos alrededor de un contenedor.",
                direccion="Parque de los Hippies, Chapinero",
                coordenadas=CoordenadaBogota(4.6486, -74.0628),
                autor_id="usr-maria",
                autor_nombre="Maria Rodriguez",
                estado="En revisión",
                fecha_creacion="29/10/2026",
            ),
            Reporte(
                reporte_id="BG-1002",
                titulo="Escombros en via publica",
                categoria="Escombros",
                descripcion="Material de construccion depositado sobre el anden peatonal.",
                direccion="Carrera 30 con calle 45, Teusaquillo",
                coordenadas=CoordenadaBogota(4.6368, -74.0835),
                autor_id="usr-maria",
                autor_nombre="Maria Rodriguez",
                estado="Pendiente",
                fecha_creacion="31/10/2026",
            ),
            Reporte(
                reporte_id="BG-1003",
                titulo="Residuos vegetales",
                categoria="Residuos vegetales",
                descripcion="Ramas y hojas acumuladas despues de una poda en zona verde.",
                direccion="Parque El Virrey, localidad de Chapinero",
                coordenadas=CoordenadaBogota(4.6736, -74.0567),
                autor_id="usr-maria",
                autor_nombre="Maria Rodriguez",
                estado="En atención",
                fecha_creacion="25/10/2026",
            ),
        ]

        self.__escribir_datos(
            {
                "usuarios": [u.to_dict() for u in usuarios_demo],
                "reportes": [r.to_dict() for r in reportes_demo],
            }
        )

    def __leer_datos(self) -> Dict[str, Any]:
        with open(self.__db_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def __escribir_datos(self, payload: Dict[str, Any]) -> None:
        with open(self.__db_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    def obtener_usuarios(self) -> List[Usuario]:
        datos = self.__leer_datos()
        resultado: List[Usuario] = []
        for u in datos.get("usuarios", []):
            if u["rol"] == "administrador":
                resultado.append(Administrador(u["id"], u["nombre"], u["correo"], u["password"]))
            else:
                resultado.append(Ciudadano(u["id"], u["nombre"], u["correo"], u["password"]))
        return resultado

    def guardar_usuarios(self, usuarios: List[Usuario]) -> None:
        datos = self.__leer_datos()
        datos["usuarios"] = [u.to_dict() for u in usuarios]
        self.__escribir_datos(datos)

    def obtener_reportes(self) -> List[Reporte]:
        datos = self.__leer_datos()
        resultado: List[Reporte] = []
        for r in datos.get("reportes", []):
            historial = [EntradaHistorial(**h) for h in r.get("historial", [])]
            resultado.append(
                Reporte(
                    reporte_id=r["id"],
                    titulo=r["titulo"],
                    categoria=r["categoria"],
                    descripcion=r["descripcion"],
                    direccion=r["direccion"],
                    coordenadas=CoordenadaBogota(r["coordenadas"]["lat"], r["coordenadas"]["lng"]),
                    autor_id=r["autor_id"],
                    autor_nombre=r["autor_nombre"],
                    estado=r["estado"],
                    fecha_creacion=r["fecha_creacion"],
                    foto_archivo=r.get("foto_archivo"),
                    historial=historial,
                )
            )
        return resultado

    def guardar_reportes(self, reportes: List[Reporte]) -> None:
        datos = self.__leer_datos()
        datos["reportes"] = [r.to_dict() for r in reportes]
        self.__escribir_datos(datos)
