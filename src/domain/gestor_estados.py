from typing import Dict, List


class GestorEstados:
    """Maquina de estados finitos que gobierna el ciclo de vida de los reportes."""

    ESTADOS_VALIDOS: List[str] = [
        "Pendiente",
        "En revisión",
        "En atención",
        "Solucionado",
        "Cerrado",
    ]

    TRANSICIONES: Dict[str, List[str]] = {
        "Pendiente": ["En revisión"],
        "En revisión": ["Pendiente", "En atención"],
        "En atención": ["En revisión", "Solucionado"],
        "Solucionado": ["En atención", "Cerrado"],
        "Cerrado": [],
    }

    @classmethod
    def obtener_transiciones_permitidas(cls, estado_actual: str) -> List[str]:
        return list(cls.TRANSICIONES.get(estado_actual, []))

    @classmethod
    def es_transicion_valida(cls, estado_actual: str, estado_siguiente: str) -> bool:
        if estado_actual == estado_siguiente:
            return True
        return estado_siguiente in cls.TRANSICIONES.get(estado_actual, [])
