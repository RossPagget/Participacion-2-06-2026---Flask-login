from app import db


class Medico(db.Model):
    __tablename__ = "medicos"

    id          = db.Column(db.Integer, primary_key=True)
    nombre      = db.Column(db.String(100), nullable=False)
    especialidad = db.Column(db.String(100), nullable=False)

    # Relación: un médico tiene muchas citas
    citas = db.relationship("Cita", backref="medico", lazy=True)

    def __repr__(self):
        return f"<Medico {self.nombre}>"
