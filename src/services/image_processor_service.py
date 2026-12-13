import io
from PIL import Image, ImageOps


class ImageProcessorService:
    """Servicio orientado a objetos para validar, editar y normalizar evidencias fotograficas."""

    MAX_BYTES: int = 18 * 1024 * 1024
    TARGET_WIDTH: int = 1440
    TARGET_HEIGHT: int = 1080

    def validar_bytes(self, contenido: bytes, mimetype: str) -> None:
        if not mimetype or not mimetype.startswith("image/"):
            raise ValueError("El archivo seleccionado no corresponde a una imagen valida.")
        if len(contenido) > self.MAX_BYTES:
            raise ValueError("La fotografia supera el limite maximo permitido de 18 MB.")

    def procesar_imagen(
        self,
        contenido: bytes,
        rotacion: int = 0,
        volteo_horizontal: bool = False,
        zoom: float = 1.0,
    ) -> bytes:
        try:
            imagen = Image.open(io.BytesIO(contenido))
            imagen = ImageOps.exif_transpose(imagen).convert("RGB")
        except Exception as exc:
            raise ValueError("No fue posible decodificar la imagen seleccionada.") from exc

        angulo = int(rotacion) % 360
        if angulo != 0:
            imagen = imagen.rotate(-angulo, expand=True)

        if volteo_horizontal:
            imagen = ImageOps.mirror(imagen)

        factor_zoom = max(1.0, min(2.5, float(zoom)))
        if factor_zoom > 1.0:
            ancho, alto = imagen.size
            nuevo_ancho = int(ancho / factor_zoom)
            nuevo_alto = int(alto / factor_zoom)
            izquierda = (ancho - nuevo_ancho) // 2
            superior = (alto - nuevo_alto) // 2
            imagen = imagen.crop((izquierda, superior, izquierda + nuevo_ancho, superior + nuevo_alto))

        normalizada = ImageOps.fit(
            imagen,
            (self.TARGET_WIDTH, self.TARGET_HEIGHT),
            method=Image.Resampling.LANCZOS,
        )

        buffer = io.BytesIO()
        normalizada.save(buffer, format="WEBP", quality=86)
        return buffer.getvalue()
