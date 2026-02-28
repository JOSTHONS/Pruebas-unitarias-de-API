# app/models/detalle_orden.py
from app import db

class DetalleOrden(db.Model):
    """
    Modelo que representa la tabla "detalle_ordenes" en PostgreSQL
    para la API de la Tienda Online.
    """
    __tablename__ = 'detalle_ordenes'

    id = db.Column(db.Integer, primary_key=True)
    orden_id = db.Column(db.Integer, db.ForeignKey('ordenes.id'))
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'))
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Numeric(10, 2), nullable=False)

    # Relaciones
    orden = db.relationship('Orden', back_populates='detalles')
    producto = db.relationship('Producto', back_populates='detalles')

    def to_dict(self):
        """Convierte el objeto a un diccionario (para enviarlo como JSON)."""
        return {
            "id": self.id,
            "producto": self.producto.nombre if self.producto else None,
            "producto_id": self.producto_id,
            "cantidad": self.cantidad,
            "precio_unitario": float(self.precio_unitario),
            "subtotal": float(self.precio_unitario * self.cantidad)
        }

    def __repr__(self):
        """Representación en texto del objeto (para depuración)."""
        return f"<DetalleOrden {self.id}: Producto {self.producto_id} x{self.cantidad}>"
