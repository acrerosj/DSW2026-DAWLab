from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    BooleanField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    InputRequired,
    Length,
    NumberRange,
    ValidationError,
)
from app.models import Equipo, Usuario


class LoginForm(FlaskForm):
    """Formulario de acceso para estudiantes y personal técnico."""

    email = StringField(
        "Correo Electrónico",
        validators=[
            DataRequired(message="Introduce tu correo electrónico."),
            Email(message="Formato de correo no válido."),
        ],
    )
    password = PasswordField(
        "Contraseña",
        validators=[DataRequired(message="Introduce tu contraseña.")],
    )
    remember = BooleanField("Mantener sesión iniciada")
    submit = SubmitField("Entrar al Laboratorio")


class EquipoForm(FlaskForm):
    """Formulario para registrar y editar equipos tecnológicos."""

    nombre = StringField(
        "Nombre del Equipo",
        validators=[
            DataRequired(message="El nombre del equipo es obligatorio."),
            Length(min=3, max=100, message="Debe tener entre 3 y 100 caracteres."),
        ],
    )
    codigo = StringField(
        "Código de Equipo (ej. LAB-101)",
        validators=[
            DataRequired(message="El código de equipo es obligatorio."),
            Length(min=4, max=20, message="Debe tener entre 4 y 20 caracteres."),
        ],
    )
    categoria = SelectField(
        "Categoría",
        choices=[
            ("Robótica", "Robótica"),
            ("Audio", "Audio"),
            ("Redes", "Redes"),
        ],
        validators=[DataRequired(message="Selecciona una categoría.")],
    )
    puntos_fianza = IntegerField(
        "Puntos de Fianza",
        default=20,
        validators=[
            DataRequired(message="Indica los puntos de fianza."),
            NumberRange(min=5, max=100, message="La fianza debe estar entre 5 y 100 puntos."),
        ],
    )
    stock = IntegerField(
        "Unidades en Stock",
        default=1,
        validators=[
            InputRequired(message="Indica las unidades disponibles."),
            NumberRange(min=0, max=50, message="El stock debe estar entre 0 y 50 unidades."),
        ],
    )
    activo = BooleanField("Equipo activo para préstamo", default=True)
    archivo_imagen = FileField(
        "Fotografía del Equipo (JPG, PNG)",
        validators=[
            FileAllowed(["jpg", "jpeg", "png"], "Solo se permiten imágenes (JPG, PNG).")
        ],
    )
    submit = SubmitField("Guardar Equipo")


class RegistroForm(FlaskForm):
    """Formulario de alta para personas estudiantes."""

    username = StringField(
        "Nombre de Usuario",
        validators=[
            DataRequired(message="El nombre de usuario es obligatorio."),
            Length(min=3, max=50, message="Debe tener entre 3 y 50 caracteres."),
        ],
    )
    email = StringField(
        "Correo Electrónico",
        validators=[
            DataRequired(message="El correo es obligatorio."),
            Email(message="Introduce un correo válido."),
        ],
    )
    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(message="La contraseña es obligatoria."),
            Length(min=6, message="Mínimo 6 caracteres."),
        ],
    )
    confirm_password = PasswordField(
        "Confirmar Contraseña",
        validators=[
            DataRequired(message="Confirma tu contraseña."),
            EqualTo("password", message="Las contraseñas no coinciden."),
        ],
    )
    submit = SubmitField("Crear Cuenta de Estudiante")

    def validate_username(self, field):
        if Usuario.query.filter_by(username=field.data).first():
            raise ValidationError("Ese nombre de usuario ya está registrado.")

    def validate_email(self, field):
        if Usuario.query.filter_by(email=field.data).first():
            raise ValidationError("Ese correo electrónico ya está registrado.")
