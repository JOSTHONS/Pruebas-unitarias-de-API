# app/models/producto.py
from app import db
from datetime import datetime

class Producto(db.Model):
    """
    Modelo que representa la tabla "productos" en PostgreSQL
    para la API de la Tienda Online.
    """
    __tablename__ = 'productos'

    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, default=0)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categorias.id'))
    activo = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    # Relación bidireccional con categorías
    categoria = db.relationship('Categoria', back_populates='productos')
    
    # Relación con detalle de ordenes
    detalles = db.relationship('DetalleOrden', back_populates='producto')

    def to_dict(self):
        """Convierte el objeto a un diccionario (para enviarlo como JSON)."""
        return {
            "id": self.id,
            "sku": self.sku,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "precio": float(self.precio),
            "stock": self.stock,
            "categoria": self.categoria.nombre if self.categoria else None,
            "categoria_id": self.categoria_id,
            "activo": self.activo,
            "fecha_creacion": self.fecha_creacion.isoformat() if self.fecha_creacion else None
        }

    def __repr__(self):
        """Representación en texto del objeto (para depuración)."""
        return f"<Producto {self.sku}: {self.nombre}>"
