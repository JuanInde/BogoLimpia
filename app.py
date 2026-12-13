import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_from_directory
from src.domain.reporte import Reporte
from src.infrastructure.image_storage_repository import ImageStorageRepository
from src.infrastructure.storage_repository import StorageRepository
from src.services.auth_service import AuthService
from src.services.image_processor_service import ImageProcessorService
from src.services.reporte_service import ReporteService

app = Flask(__name__)
app.secret_key = os.environ.get("BOGOLIMPIA_SECRET", "bogolimpia-academic-mvp-2026")

# Instanciacion de repositorios y servicios orientados a objetos
storage_repo = StorageRepository()
image_repo = ImageStorageRepository()
auth_service = AuthService(storage_repo)
reporte_service = ReporteService(storage_repo, image_repo)
image_processor = ImageProcessorService()


def obtener_usuario_sesion():
    return auth_service.buscar_por_id(session.get("user_id"))


@app.route("/", methods=["GET"])
def index():
    usuario = obtener_usuario_sesion()
    if usuario:
        return redirect(url_for("dashboard"))
    return render_template("login.html", error=None, modo="login")


@app.route("/login", methods=["POST"])
def login():
    correo = request.form.get("correo", "")
    password = request.form.get("password", "")
    try:
        usuario = auth_service.iniciar_sesion(correo, password)
        session["user_id"] = usuario.id
        return redirect(url_for("dashboard"))
    except ValueError as exc:
        return render_template("login.html", error=str(exc), modo="login")


@app.route("/registro", methods=["POST"])
def registro():
    nombre = request.form.get("nombre", "")
    correo = request.form.get("correo", "")
    password = request.form.get("password", "")
    try:
        usuario = auth_service.registrar_ciudadano(nombre, correo, password)
        session["user_id"] = usuario.id
        return redirect(url_for("dashboard"))
    except ValueError as exc:
        return render_template("login.html", error=str(exc), modo="registro")


@app.route("/logout", methods=["POST", "GET"])
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard", methods=["GET"])
def dashboard():
    usuario = obtener_usuario_sesion()
    if not usuario:
        return redirect(url_for("index"))
    return render_template(
        "dashboard.html",
        usuario=usuario,
        categorias=Reporte.CATEGORIAS_PERMITIDAS,
    )


@app.route("/uploads/<path:filename>")
def servir_foto(filename: str):
    return send_from_directory(image_repo.upload_dir, filename)


# --- API REST conectada a los servicios POO ---

@app.route("/api/reportes", methods=["GET"])
def api_listar_reportes():
    usuario = obtener_usuario_sesion()
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    busqueda = request.args.get("busqueda", "")
    estado = request.args.get("estado", "Todos")
    categoria = request.args.get("categoria", "Todas")

    reportes = reporte_service.filtrar_reportes(busqueda, estado, categoria)
    data = []
    for r in reportes:
        item = r.to_dict()
        item["puede_editar_foto"] = usuario.puede_editar_fotografia(r.autor_id)
        data.append(item)

    return jsonify(
        {
            "reportes": data,
            "indicadores": reporte_service.obtener_indicadores(),
            "es_admin": usuario.puede_gestionar_estados(),
        }
    )


@app.route("/api/reportes/verificar-proximidad", methods=["GET"])
def api_verificar_proximidad():
    try:
        lat = float(request.args.get("lat", 0))
        lng = float(request.args.get("lng", 0))
        duplicado = reporte_service.verificar_posible_duplicado(lat, lng)
        if duplicado:
            return jsonify({"duplicado": True, "mensaje": f"Advertencia: existe el reporte activo {duplicado.id} ({duplicado.titulo}) a menos de 60 metros."})
        return jsonify({"duplicado": False})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/reportes", methods=["POST"])
def api_crear_reporte():
    usuario = obtener_usuario_sesion()
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    try:
        titulo = request.form.get("titulo", "")
        categoria = request.form.get("categoria", "")
        direccion = request.form.get("direccion", "")
        descripcion = request.form.get("descripcion", "")
        lat = float(request.form.get("lat", "nan"))
        lng = float(request.form.get("lng", "nan"))

        foto_procesada = None
        archivo = request.files.get("foto")
        if archivo and archivo.filename:
            raw_bytes = archivo.read()
            image_processor.validar_bytes(raw_bytes, archivo.mimetype)
            rotacion = int(request.form.get("rotacion", 0))
            volteo = request.form.get("volteo_horizontal", "false").lower() == "true"
            zoom = float(request.form.get("zoom", 1.0))
            foto_procesada = image_processor.procesar_imagen(raw_bytes, rotacion, volteo, zoom)

        creado = reporte_service.crear_reporte(
            usuario=usuario,
            titulo=titulo,
            categoria=categoria,
            descripcion=descripcion,
            direccion=direccion,
            lat=lat,
            lng=lng,
            foto_bytes=foto_procesada,
        )
        return jsonify({"ok": True, "reporte": creado.to_dict()}), 201
    except (ValueError, PermissionError) as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/reportes/<reporte_id>/estado", methods=["POST"])
def api_actualizar_estado(reporte_id: str):
    usuario = obtener_usuario_sesion()
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    payload = request.get_json(silent=True) or {}
    nuevo_estado = payload.get("estado", "")
    observacion = payload.get("observacion", "")

    try:
        actualizado = reporte_service.actualizar_estado(usuario, reporte_id, nuevo_estado, observacion)
        return jsonify({"ok": True, "reporte": actualizado.to_dict()})
    except (ValueError, PermissionError) as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/reportes/<reporte_id>/foto", methods=["POST"])
def api_actualizar_foto(reporte_id: str):
    usuario = obtener_usuario_sesion()
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    try:
        accion = request.form.get("accion", "reemplazar")
        if accion == "eliminar":
            actualizado = reporte_service.reemplazar_fotografia(usuario, reporte_id, None)
            return jsonify({"ok": True, "reporte": actualizado.to_dict()})

        archivo = request.files.get("foto")
        if not archivo or not archivo.filename:
            raise ValueError("Debe seleccionar un archivo de imagen.")
        raw_bytes = archivo.read()
        image_processor.validar_bytes(raw_bytes, archivo.mimetype)
        rotacion = int(request.form.get("rotacion", 0))
        volteo = request.form.get("volteo_horizontal", "false").lower() == "true"
        zoom = float(request.form.get("zoom", 1.0))
        procesada = image_processor.procesar_imagen(raw_bytes, rotacion, volteo, zoom)

        actualizado = reporte_service.reemplazar_fotografia(usuario, reporte_id, procesada)
        return jsonify({"ok": True, "reporte": actualizado.to_dict()})
    except (ValueError, PermissionError) as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    app.run(debug=True, port=5000)
