# BogoLimpia — Plataforma Web de Reporte y Seguimiento de Puntos Críticos de Residuos en Bogotá (Python POO)

Prototipo funcional implementado en **Python 3** bajo el paradigma de **Programación Orientada a Objetos (POO)** para el registro ciudadano, visualización geográfica y seguimiento administrativo de puntos críticos de acumulación de residuos en Bogotá D.C.

## Arquitectura Orientada a Objetos

- `src/domain/`: Entidades y objetos de valor (`Usuario`, `Ciudadano`, `Administrador`, `CoordenadaBogota`, `GestorEstados`, `Reporte`, `EntradaHistorial`).
- `src/infrastructure/`: Repositorios de persistencia local (`StorageRepository` en JSON y `ImageStorageRepository` en directorio local).
- `src/services/`: Lógica de casos de uso (`AuthService`, `ReporteService`, `ImageProcessorService` con Pillow).
- `app.py`: Controlador web Flask que expone la interfaz y los endpoints REST conectando la capa visual con los servicios POO.
- `templates/` y `static/`: Interfaz web responsiva con cartografía interactiva mediante **Leaflet** y **OpenStreetMap**.

## Instalación y Ejecución Local

```bash
# 1. Crear y activar entorno virtual
python -m venv venv
# En Windows:
venv\Scripts\activate
# En Linux/macOS:
# source venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar la aplicación
python app.py
```

Abrir en el navegador: `http://127.0.0.1:5000`

## Cuentas de Demostración

- **Administrador:** `admin@bogolimpia.test` / `Admin123*`
- **Ciudadano:** `maria@bogolimpia.test` / `Ciudadano123*`

## Autor

**Juan Felipe Diaz Lozano** — Ingeniería de Software, Corporación Universitaria Iberoamericana (2026).
