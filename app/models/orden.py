# app/models/orden.py
from app import db
from datetime import datetime

class Orden(db.Model):
    """
    Modelo que representa la tabla "ordenes" en PostgreSQL
    para la API de la Tienda Online.
    """
    __tablename__ = 'ordenes'

    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'))
    total = db.Column(db.Numeric(10, 2), nullable=False)
    estado = db.Column(db.String(20), default='pendiente')
    fecha = db.Column(db.DateTime, default=datetime.utcnow)

    # Relaciones
    cliente = db.relationship('Cliente', back_populates='ordenes')
    detalles = db.relationship('DetalleOrden', back_populates='orden')

    def to_dict(self):
        """Convierte el objeto a un diccionario (para enviarlo como JSON)."""
        return {
            "id": self.id,
            "cliente": f"{self.cliente.nombre}",
            "cliente_id": self.cliente_id,
            "total": float(self.total),
            "estado": self.estado,
            "fecha": self.fecha.isoformat(),
            "detalles": [d.to_dict() for d in self.detalles]
        }

    def __repr__(self):
        """Representación en texto del objeto (para depuración)."""
        return f"<Orden {self.id}: Total ${self.total}>"
