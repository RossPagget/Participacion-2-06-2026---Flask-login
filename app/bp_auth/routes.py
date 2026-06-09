from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from urllib.parse import urlparse, urljoin  # Para validar que la redirección sea segura
from app import db
from app.bp_auth.models import Usuario

# Añadido template_folder para asegurar la ruta de vistas
bp_auth = Blueprint("auth", __name__, template_folder="templates")


def es_url_segura(target):
    """Verifica que la URL de redirección pertenezca al mismo servidor."""
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc


@bp_auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("medicos.listar"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        # Validaciones básicas
        if not username or not email or not password:
            flash("Todos los campos son obligatorios.", "danger")
            return render_template("bp_auth/register.html", username=username, email=email)

        if Usuario.query.filter_by(username=username).first():
            flash("El nombre de usuario ya existe.", "danger")
            return render_template("bp_auth/register.html", email=email) # Devolvemos el email para no reescribir

        if Usuario.query.filter_by(email=email).first():
            flash("El email ya está registrado.", "danger")
            return render_template("bp_auth/register.html", username=username) # Devolvemos el username

        usuario = Usuario(username=username, email=email)
        usuario.set_password(password)
        db.session.add(usuario)
        db.session.commit()

        flash("Registro exitoso. Inicia sesión.", "success")
        return redirect(url_for("auth.login"))

    return render_template("bp_auth/register.html")


@bp_auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("medicos.listar"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        usuario = Usuario.query.filter_by(username=username).first()

        if usuario and usuario.check_password(password):
            login_user(usuario, remember=remember)
            flash(f"Bienvenido, {usuario.username}!", "success")
            
            # PROTECCIÓN: Validar que 'next' sea una URL segura dentro de tu sitio
            next_page = request.args.get("next")
            if not next_page or not es_url_segura(next_page):
                next_page = url_for("medicos.listar")
                
            return redirect(next_page)

        flash("Usuario o contraseña incorrectos.", "danger")

    return render_template("bp_auth/login.html")


@bp_auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Has cerrado sesión.", "info")
    return redirect(url_for("auth.login"))