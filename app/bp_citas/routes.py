from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.bp_citas.models import Cita
from app.bp_medicos.models import Medico
from app.bp_pacientes.models import Paciente

bp_citas = Blueprint("citas", __name__, template_folder="templates")


@bp_citas.route("/")
def listar():
    citas = Cita.query.all()
    return render_template("bp_citas/index.html", citas=citas)


@bp_citas.route("/nueva", methods=["GET", "POST"])
def nueva():
    medicos   = Medico.query.all()
    pacientes = Paciente.query.all()
    if request.method == "POST":
        fecha       = request.form.get("fecha", "").strip()
        hora        = request.form.get("hora", "").strip()
        medico_id   = request.form.get("medico_id")
        paciente_id = request.form.get("paciente_id")
        if not fecha or not hora or not medico_id or not paciente_id:
            flash("Todos los campos son obligatorios.", "error")
            return render_template("bp_citas/nueva.html", medicos=medicos, pacientes=pacientes)
        db.session.add(Cita(
            fecha=fecha,
            hora=hora,
            medico_id=int(medico_id),
            paciente_id=int(paciente_id)
        ))
        db.session.commit()
        flash("Cita registrada correctamente.")
        return redirect(url_for("citas.listar"))
    return render_template("bp_citas/nueva.html", medicos=medicos, pacientes=pacientes)


@bp_citas.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    cita      = Cita.query.get_or_404(id)
    medicos   = Medico.query.all()
    pacientes = Paciente.query.all()
    if request.method == "POST":
        cita.fecha       = request.form.get("fecha", "").strip()
        cita.hora        = request.form.get("hora", "").strip()
        cita.medico_id   = int(request.form.get("medico_id"))
        cita.paciente_id = int(request.form.get("paciente_id"))
        if not cita.fecha or not cita.hora:
            flash("Todos los campos son obligatorios.", "error")
            return render_template("bp_citas/editar.html", cita=cita, medicos=medicos, pacientes=pacientes)
        db.session.commit()
        flash("Cita actualizada.")
        return redirect(url_for("citas.listar"))
    return render_template("bp_citas/editar.html", cita=cita, medicos=medicos, pacientes=pacientes)


@bp_citas.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    cita = Cita.query.get_or_404(id)
    db.session.delete(cita)
    db.session.commit()
    flash("Cita eliminada.")
    return redirect(url_for("citas.listar"))
