from flask import (
    Blueprint,
    flash,
    make_response,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import login_required
from app.models import db, Equipo

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def home():
    return redirect(url_for("public.mostrar_catalogo"))


@public_bp.route("/catalogo")
def mostrar_catalogo():
    consulta = Equipo.query
    busqueda = request.args.get("buscar", "").strip()

    if busqueda:
        consulta = consulta.filter(Equipo.nombre.ilike(f"%{busqueda}%"))

    categoria_actual = request.cookies.get("filtro_categoria")

    equipos = consulta.all()

    return render_template(
        "catalogo.html",
        lista_equipos=equipos,
        busqueda=busqueda,
        categoria_actual=categoria_actual,
    )


@public_bp.route("/equipo/<int:equipo_id>")
def ver_equipo(equipo_id):
    equipo = db.get_or_404(Equipo, equipo_id)
    return render_template("equipo_detalle.html", equipo=equipo)


@public_bp.route("/filtrar/<string:categoria>")
def guardar_filtro(categoria):
    respuesta = make_response(redirect(url_for("public.mostrar_catalogo")))
    respuesta.set_cookie(
        "filtro_categoria",
        value=categoria,
        max_age=60 * 60 * 24 * 7,
        httponly=True,
        samesite="Lax",
    )
    return redirect(url_for("public.mostrar_catalogo"))


@public_bp.route("/prestamo/anadir/<int:equipo_id>", methods=["POST"])
@login_required
def anadir_a_prestamo(equipo_id):
    equipo = db.get_or_404(Equipo, equipo_id)
    session.permanent = True

    if "prestamo" not in session:
        session["prestamo"] = []

    session["prestamo"].append(equipo.id)
    flash(f"Equipo '{equipo.nombre}' añadido a tu solicitud de préstamo.", "exito")
    return redirect(url_for("public.mostrar_catalogo"))


@public_bp.route("/prestamo")
@login_required
def ver_prestamo():
    ids_prestamo = session.get("prestamo", [])

    if ids_prestamo:
        equipos = Equipo.query.filter(Equipo.id.in_(ids_prestamo)).all()
    else:
        equipos = []

    puntos_usados = 0
    puntos_disponibles = 100

    return render_template(
        "prestamo.html",
        equipos=equipos,
        puntos_usados=puntos_usados,
        puntos_disponibles=puntos_disponibles,
    )


@public_bp.route("/prestamo/quitar/<int:equipo_id>", methods=["POST"])
@login_required
def quitar_de_prestamo(equipo_id):
    prestamo = session.get("prestamo", [])

    if equipo_id in prestamo:
        prestamo.remove(equipo_id)
        session.modified = True
        flash("Equipo retirado de tu solicitud de préstamo.", "info")

    return redirect(url_for("public.ver_prestamo"))


@public_bp.route("/prestamo/confirmar", methods=["POST"])
@login_required
def confirmar_prestamo():
    return redirect(url_for("public.mostrar_catalogo"))
