from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()


def create_app():
    app = Flask(__name__)

    # ── Configuración ────────────────────────────────────────────────────────
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///medicontrol.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = "medicontrol-secret-2026"

    # ── Inicializar extensiones ──────────────────────────────────────────────
    db.init_app(app)
    migrate.init_app(app, db)

    # ── Configurar Flask-Login ───────────────────────────────────────────────
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"          # redirige aquí si no autenticado
    login_manager.login_message = "Inicia sesión para acceder."
    login_manager.login_message_category = "warning"

    # user_loader: le dice a Flask-Login cómo cargar un usuario desde la BD
    from app.bp_auth.models import Usuario

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    # ── Importar modelos (necesario para que Migrate los detecte) ────────────
    from app.bp_medicos.models import Medico       # noqa: F401
    from app.bp_pacientes.models import Paciente   # noqa: F401
    from app.bp_citas.models import Cita           # noqa: F401

    # ── Registrar Blueprints ─────────────────────────────────────────────────
    from app.bp_auth.routes import bp_auth
    from app.bp_medicos.routes import bp_medicos
    from app.bp_pacientes.routes import bp_pacientes
    from app.bp_citas.routes import bp_citas

    app.register_blueprint(bp_auth,       url_prefix="/auth")
    app.register_blueprint(bp_medicos,    url_prefix="/medicos")
    app.register_blueprint(bp_pacientes,  url_prefix="/pacientes")
    app.register_blueprint(bp_citas,      url_prefix="/citas")

    # ── Ruta raíz ────────────────────────────────────────────────────────────
    from flask import redirect, url_for

    @app.route("/")
    def index():
        return redirect(url_for("medicos.listar"))

    return app