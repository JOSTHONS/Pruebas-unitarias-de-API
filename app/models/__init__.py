# app/models/__init__.py
"""
Este archivo permite importar todos los modelos desde un solo lugar.
Por ejemplo: from app.models import Estudiante, Materia, Calificacion, Usuario, Categoria, Producto, Cliente, Orden, DetalleOrden
"""
from .estudiante import Estudiante
from .materia import Materia
from .calificacion import Calificacion
from .usuario import Usuario

# Boss Level Models (TechStore)
from .categoria import Categoria
from .producto import Producto
from .cliente import Cliente
from .orden import Orden
from .detalle_orden import DetalleOrden
