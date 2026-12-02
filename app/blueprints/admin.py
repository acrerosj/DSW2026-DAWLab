import os
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    url_for,
)
from flask_login import current_user
from werkzeug.utils import secure_filename
from app.models import db, login_manager, Equipo
from app.forms import EquipoForm

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.before_request
def verificar_permisos_tecnico():
    if not current_user.is_authenticated:
        return login_manager.unauthorized()
    if not current_user.es_tecnico:
        abort(403)


@admin_bp.route("/equipo/nuevo", methods=["GET", "POST"])
def crear_equipo():
    form = EquipoForm()

    if form.validate_on_submit():
        nombre_imagen = None

        if form.archivo_imagen.data:
            archivo = form.archivo_imagen.data
            nombre_imagen = secure_filename(archivo.filename)
            carpeta_subidas = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(carpeta_subidas, exist_ok=True)
            archivo.save(os.path.join(carpeta_subidas, nombre_imagen))

        nuevo_equipo = Equipo(
            nombre=form.nombre.data,
            codigo=form.codigo.data,
            categoria=form.categoria.data,
            puntos_fianza=form.puntos_fianza.data,
            stock=form.stock.data,
            activo=form.activo.data,
            imagen=nombre_imagen,
        )

        db.session.add(nuevo_equipo)
        db.session.commit()
        flash("Equipo registrado en el inventario del laboratorio.", "exito")
        return redirect(url_for("public.mostrar_catalogo"))

    return render_template(
        "equipo_form.html",
        form=form,
        titulo="Registrar Nuevo Equipo",
    )


@admin_bp.route("/equipo/<int:equipo_id>/editar", methods=["GET", "POST"])
def editar_equipo(equipo_id):
    equipo = db.get_or_404(Equipo, equipo_id)
    form = EquipoForm(obj=equipo)

    if form.validate_on_submit():
        equipo.nombre = form.nombre.data
        equipo.codigo = form.codigo.data
        equipo.categoria = form.categoria.data
        equipo.stock = form.stock.data
        equipo.activo = form.activo.data

        if form.archivo_imagen.data:
            archivo = form.archivo_imagen.data
            nombre_imagen = secure_filename(archivo.filename)
            carpeta_subidas = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(carpeta_subidas, exist_ok=True)
            archivo.save(os.path.join(carpeta_subidas, nombre_imagen))

            if equipo.imagen and equipo.imagen != nombre_imagen:
                ruta_antigua = os.path.join(carpeta_subidas, equipo.imagen)
                if os.path.exists(ruta_antigua):
                    os.remove(ruta_antigua)

            equipo.imagen = nombre_imagen
        else:
            equipo.imagen = None

        db.session.commit()
        flash("Ficha del equipo actualizada con éxito.", "exito")
        return redirect(url_for("public.mostrar_catalogo"))

    return render_template(
        "equipo_form.html",
        form=form,
        titulo="Editar Equipo",
        equipo=equipo,
    )


@admin_bp.route("/equipo/<int:equipo_id>/estado", methods=["POST"])
def cambiar_estado(equipo_id):
    equipo = db.get_or_404(Equipo, equipo_id)
    equipo.activo = not equipo.activo
    db.session.commit()

    if equipo.activo:
        flash(f"El equipo '{equipo.nombre}' está nuevamente activo para préstamo.", "exito")
    else:
        flash(f"El equipo '{equipo.nombre}' ha sido desactivado del catálogo.", "info")

    return redirect(url_for("public.mostrar_catalogo"))
