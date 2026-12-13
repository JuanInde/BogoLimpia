import math
from typing import Dict


class CoordenadaBogota:
    """Objeto de valor que encapsula y valida coordenadas geograficas dentro de Bogota D.C."""

    LAT_MIN: float = 4.45
    LAT_MAX: float = 4.84
    LNG_MIN: float = -74.24
    LNG_MAX: float = -73.98

    def __init__(self, lat: float, lng: float) -> None:
        if not self.es_valida_en_bogota(lat, lng):
            raise ValueError("Las coordenadas seleccionadas estan fuera del rango geografico de Bogota D.C.")
        self.__lat: float = round(float(lat), 6)
        self.__lng: float = round(float(lng), 6)

    @property
    def lat(self) -> float:
        return self.__lat

    @property
    def lng(self) -> float:
        return self.__lng

    @classmethod
    def es_valida_en_bogota(cls, lat: float, lng: float) -> bool:
        try:
            lat_f = float(lat)
            lng_f = float(lng)
        except (TypeError, ValueError):
            return False
        return (
            not math.isnan(lat_f)
            and not math.isnan(lng_f)
            and cls.LAT_MIN <= lat_f <= cls.LAT_MAX
            and cls.LNG_MIN <= lng_f <= cls.LNG_MAX
        )

    def distancia_metros_hasta(self, otra: "CoordenadaBogota") -> float:
        radio_tierra = 6371000.0
        d_lat = math.radians(otra.lat - self.__lat)
        d_lng = math.radians(otra.lng - self.__lng)
        a = (
            math.sin(d_lat / 2) ** 2
            + math.cos(math.radians(self.__lat))
            * math.cos(math.radians(otra.lat))
            * math.sin(d_lng / 2) ** 2
        )
        return radio_tierra * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    def to_dict(self) -> Dict[str, float]:
        return {"lat": self.__lat, "lng": self.__lng}
