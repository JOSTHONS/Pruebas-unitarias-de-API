# app/models/categoria.py
from app import db

class Categoria(db.Model):
    """
    Modelo que representa la tabla "categorias" en PostgreSQL
    para la API de la Tienda Online.
    """
    __tablename__ = 'categorias'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    descripcion = db.Column(db.Text)

    # Relación: una categoría tiene muchos productos
    productos = db.relationship('Producto', back_populates='categoria')

    def to_dict(self):
        """Convierte el objeto a un diccionario (para enviarlo como JSON)."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion
        }

    def __repr__(self):
        """Representación en texto del objeto (para depuración)."""
        return f"<Categoria {self.id}: {self.nombre}>"
