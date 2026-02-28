# app/models/cliente.py
from app import db

class Cliente(db.Model):
    """
    Modelo que representa la tabla "clientes" en PostgreSQL
    para la API de la Tienda Online.
    """
    __tablename__ = 'clientes'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    telefono = db.Column(db.String(20))
    direccion = db.Column(db.Text)

    # Relación: un cliente tiene muchas ordenes
    ordenes = db.relationship('Orden', back_populates='cliente')

    def to_dict(self):
        """Convierte el objeto a un diccionario (para enviarlo como JSON)."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "email": self.email,
            "telefono": self.telefono,
            "direccion": self.direccion,
            "total_ordenes": len(self.ordenes)
        }

    def __repr__(self):
        """Representación en texto del objeto (para depuración)."""
        return f"<Cliente {self.id}: {self.nombre} ({self.email})>"
