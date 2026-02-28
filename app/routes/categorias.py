# app/routes/categorias.py
from flask import Blueprint, jsonify, request
from app import db
from app.models.categoria import Categoria

categorias_bp = Blueprint('categorias', __name__, url_prefix='/api/categorias')

@categorias_bp.route("", methods=["GET"])
def obtener_categorias():
    """
    Obtiene todas las categorías.
    ---
    tags:
      - Categorias
    responses:
      200:
        description: Lista de todas las categorías disponibles
    """
    categorias = Categoria.query.all()
    return jsonify([c.to_dict() for c in categorias]), 200

@categorias_bp.route("/<int:id>", methods=["GET"])
def obtener_categoria(id):
    """
    Obtiene una categoría por su ID.
    ---
    tags:
      - Categorias
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID de la categoría
    responses:
      200:
        description: Detalles de la categoría
      404:
        description: Categoría no encontrada
    """
    categoria = Categoria.query.get_or_404(id)
    return jsonify(categoria.to_dict()), 200

@categorias_bp.route("", methods=["POST"])
def crear_categoria():
    """
    Crea una nueva categoría.
    ---
    tags:
      - Categorias
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [nombre]
          properties:
            nombre:
              type: string
              example: "Laptops"
            descripcion:
              type: string
              example: "Laptops y computadoras portátiles"
    responses:
      201:
        description: Categoría creada con éxito
      400:
        description: Error de validación o la categoría ya existe
    """
    datos = request.get_json()
    if not datos or "nombre" not in datos:
        return jsonify({"error": "El nombre es obligatorio"}), 400

    if getattr(Categoria.query.filter_by(nombre=datos.get("nombre")), "first", lambda: None)():
        return jsonify({"error": "La categoría ya existe"}), 400

    nueva_categoria = Categoria(
        nombre=datos["nombre"],
        descripcion=datos.get("descripcion", "")
    )
    db.session.add(nueva_categoria)
    db.session.commit()

    return jsonify(nueva_categoria.to_dict()), 201

@categorias_bp.route("/<int:id>", methods=["PUT"])
def actualizar_categoria(id):
    """
    Actualiza una categoría existente.
    ---
    tags:
      - Categorias
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID de la categoría a actualizar
      - in: body
        name: body
        schema:
          type: object
          properties:
            nombre:
              type: string
              example: "Laptops Gaming"
            descripcion:
              type: string
              example: "Laptops de alto rendimiento para juegos"
    responses:
      200:
        description: Categoría actualizada con éxito
      404:
        description: Categoría no encontrada
    """
    categoria = Categoria.query.get_or_404(id)
    datos = request.get_json()

    if "nombre" in datos:
        categoria.nombre = datos["nombre"]
    if "descripcion" in datos:
        categoria.descripcion = datos["descripcion"]

    db.session.commit()
    return jsonify({"mensaje": "Actualizado", "categoria": categoria.to_dict()}), 200

@categorias_bp.route("/<int:id>", methods=["DELETE"])
def eliminar_categoria(id):
    """
    Elimina físicamente una categoría (Solo si no tiene productos).
    ---
    tags:
      - Categorias
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID de la categoría a eliminar
    responses:
      200:
        description: Categoría eliminada
      400:
        description: La categoría no puede ser eliminada porque tiene productos asociados
      404:
        description: Categoría no encontrada
    """
    categoria = Categoria.query.get_or_404(id)
    
    if categoria.productos:
         return jsonify({"error": "No se puede eliminar porque tiene productos asociados"}), 400
         
    db.session.delete(categoria)
    db.session.commit()
    return jsonify({"mensaje": f"Categoría {categoria.nombre} eliminada"}), 200
