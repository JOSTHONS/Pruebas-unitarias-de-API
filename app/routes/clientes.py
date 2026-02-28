# app/routes/clientes.py
from flask import Blueprint, jsonify, request
from app import db
from app.models.cliente import Cliente

clientes_bp = Blueprint('clientes', __name__, url_prefix='/api/clientes')

@clientes_bp.route("", methods=["GET"])
def obtener_clientes():
    """
    Obtiene todos los clientes registrados.
    ---
    tags:
      - Clientes
    responses:
      200:
        description: Lista de clientes
    """
    clientes = Cliente.query.all()
    return jsonify([c.to_dict() for c in clientes]), 200

@clientes_bp.route("/<int:id>", methods=["GET"])
def obtener_cliente(id):
    """
    Obtiene un cliente por su ID.
    ---
    tags:
      - Clientes
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID del cliente
    responses:
      200:
        description: Detalles del cliente
      404:
        description: Cliente no encontrado
    """
    cliente = Cliente.query.get_or_404(id)
    return jsonify(cliente.to_dict()), 200

@clientes_bp.route("", methods=["POST"])
def crear_cliente():
    """
    Crea un nuevo cliente.
    ---
    tags:
      - Clientes
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [nombre, email]
          properties:
            nombre:
              type: string
              example: "Carlos Morales"
            email:
              type: string
              example: "cmorales@empresa.com"
            telefono:
              type: string
              example: "555-1234-5678"
            direccion:
              type: string
              example: "Av. Principal 123, Ciudad"
    responses:
      201:
        description: Cliente registrado con éxito
      400:
        description: Faltan datos o el email ya está registrado
    """
    datos = request.get_json()
    
    if "nombre" not in datos or "email" not in datos:
        return jsonify({"error": "nombre y email son obligatorios"}), 400

    if getattr(Cliente.query.filter_by(email=datos.get("email")), "first", lambda: None)():
        return jsonify({"error": "El email ya está registrado"}), 400

    nuevo = Cliente(
        nombre=datos["nombre"],
        email=datos["email"],
        telefono=datos.get("telefono"),
        direccion=datos.get("direccion")
    )
    db.session.add(nuevo)
    db.session.commit()
    
    return jsonify(nuevo.to_dict()), 201

@clientes_bp.route("/<int:id>", methods=["PUT"])
def actualizar_cliente(id):
    """
    Actualiza la información de un cliente.
    ---
    tags:
      - Clientes
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID del cliente
      - in: body
        name: body
        schema:
          type: object
          properties:
            telefono:
              type: string
              example: "555-9876-5432"
            direccion:
              type: string
              example: "Nueva Dirección 456"
    responses:
      200:
        description: Cliente actualizado
      404:
        description: Cliente no encontrado
    """
    cliente = Cliente.query.get_or_404(id)
    datos = request.get_json()

    if "nombre" in datos: cliente.nombre = datos["nombre"]
    if "email" in datos: cliente.email = datos["email"]
    if "telefono" in datos: cliente.telefono = datos["telefono"]
    if "direccion" in datos: cliente.direccion = datos["direccion"]

    db.session.commit()
    return jsonify({"mensaje": "Actualizado", "cliente": cliente.to_dict()}), 200

# Usaremos borrado físico para clientes ya que no tenemos columna 'activo'.
# En producción, si un cliente ya tiene ordenes ligadas, esto fallará por FK constraints.
@clientes_bp.route("/<int:id>", methods=["DELETE"])
def eliminar_cliente(id):
    """
    Elimina físicamente a un cliente (Fallará si tiene compras registradas).
    ---
    tags:
      - Clientes
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID del cliente
    responses:
      200:
        description: Cliente eliminado
      400:
        description: No se puede eliminar por integridad referencial
      404:
        description: Cliente no encontrado
    """
    cliente = Cliente.query.get_or_404(id)
    if cliente.ordenes:
         return jsonify({"error": "No se puede eliminar porque tiene órdenes de compra asociadas"}), 400
         
    db.session.delete(cliente)
    db.session.commit()
    return jsonify({"mensaje": f"Cliente {cliente.nombre} eliminado"}), 200
