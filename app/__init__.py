from flask import Flask, render_template
from app.config import Config
from app.models import db, login_manager, Equipo, Usuario
from flask_debugtoolbar import DebugToolbarExtension


def create_app(config_class=Config):
    """Factoría de aplicaciones de DAW-Lab."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)

    DebugToolbarExtension(app)

    from app.blueprints.public import public_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.admin import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(403)
    def acceso_prohibido(e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def pagina_no_encontrada(e):
        return render_template("404.html"), 404

    with app.app_context():
        db.create_all()

        if not Equipo.query.first():
            equipos_iniciales = [
                Equipo(
                    codigo="LAB-101",
                    nombre="Kit Arduino Uno",
                    categoria="Robótica",
                    puntos_fianza=25,
                    stock=3,
                    activo=True,
                ),
                Equipo(
                    codigo="LAB-102",
                    nombre="Grabadora Zoom H4n",
                    categoria="Audio",
                    puntos_fianza=45,
                    stock=1,
                    activo=True,
                ),
                Equipo(
                    codigo="LAB-103",
                    nombre="Switch Gestionable 8P",
                    categoria="Redes",
                    puntos_fianza=40,
                    stock=0,
                    activo=True,
                ),
                Equipo(
                    codigo="LAB-104",
                    nombre="Dron Programable",
                    categoria="Robótica",
                    puntos_fianza=60,
                    stock=2,
                    activo=False,
                ),
            ]
            db.session.add_all(equipos_iniciales)
            db.session.commit()

        if not Usuario.query.first():
            tecnico = Usuario(
                username="tecnico_lab",
                email="tecnico@dawlab.edu",
                rol="tecnico",
            )
            tecnico.set_password("tec123")

            estudiante = Usuario(
                username="estudiante_ana",
                email="estudiante@dawlab.edu",
                rol="estudiante",
            )
            estudiante.set_password("est123")

            db.session.add_all([tecnico, estudiante])
            db.session.commit()

    return app
