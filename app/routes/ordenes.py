# app/routes/ordenes.py
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.orden import Orden
from app.models.detalle_orden import DetalleOrden
from app.models.producto import Producto
from app.models.cliente import Cliente

ordenes_bp = Blueprint('ordenes', __name__, url_prefix='/api/ordenes')

@ordenes_bp.route("", methods=["POST"])
@jwt_required()
def procesar_orden():
    """
    Procesa una nueva orden de compra.
    Requiere autenticación JWT.
    ---
    tags:
      - Ordenes
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [cliente_id, productos]
          properties:
            cliente_id:
              type: integer
              example: 1
            productos:
              type: array
              items:
                type: object
                properties:
                  producto_id:
                    type: integer
                    example: 1
                  cantidad:
                    type: integer
                    example: 2
    responses:
      201:
        description: Orden procesada exitosamente
      400:
        description: Error al procesar (stock insuficiente, cliente no existe, etc)
      401:
        description: Token faltante o inválido
      500:
        description: Error interno, transacción revertida
    """
    datos = request.get_json()
    total = 0
    detalles = []
    errores = []

    # Validar cliente
    cliente = Cliente.query.get(datos.get("cliente_id"))
    if not cliente:
        return jsonify({"error": "El cliente_id no existe"}), 400

    if not datos.get("productos") or not isinstance(datos["productos"], list):
        return jsonify({"error": "Debe enviar una lista de productos"}), 400

    # Validar cada producto antes de crear la orden
    for item in datos["productos"]:
        producto = Producto.query.get(item.get("producto_id"))
        
        if not producto:
            errores.append(f"Producto ID {item.get('producto_id')} no existe")
            continue
        
        if not producto.activo:
             errores.append(f"Producto {producto.nombre} no está activo")
             continue
             
        cantidad = item.get("cantidad", 0)
        if cantidad <= 0:
            errores.append(f"Cantidad inválida para producto ID {producto.id}")
            continue

        if producto.stock < cantidad:
            errores.append(f"Stock insuficiente para {producto.nombre}. Disponible: {producto.stock}")
            continue
        
        subtotal = float(producto.precio) * cantidad
        total += subtotal
        detalles.append({
            "producto": producto,
            "cantidad": cantidad,
            "precio_unitario": float(producto.precio)
        })
    
    # Si hay errores, no procesar la orden
    if errores:
        return jsonify({"error": "No se pudo procesar", "detalles": errores}), 400
    
    # Crear la orden (todo en una sola transacción)
    try:
        orden = Orden(cliente_id=cliente.id, total=total)
        db.session.add(orden)
        db.session.flush()  # Obtener el ID de la orden sin hacer commit definitivo
        
        for d in detalles:
            # Crear detalle de orden
            detalle = DetalleOrden(
                orden_id=orden.id,
                producto_id=d["producto"].id,
                cantidad=d["cantidad"],
                precio_unitario=d["precio_unitario"]
            )
            db.session.add(detalle)
            
            # Reducir stock del producto
            d["producto"].stock -= d["cantidad"]
        
        db.session.commit()  # Confirmar todos los cambios juntos (Commit)
        
        return jsonify({
            "mensaje": "Orden procesada exitosamente",
            "orden_id": orden.id,
            "total": total,
            "productos_comprados": len(detalles)
        }), 201
        
    except Exception as e:
        db.session.rollback()  # Si algo falla en la BD, deshacer TODO (Rollback)
        return jsonify({"error": "Error interno procesando la transacción", "detalle": str(e)}), 500
        
@ordenes_bp.route("/<int:id>", methods=["GET"])
@jwt_required()
def obtener_orden(id):
    """
    Obtiene los detalles de una orden específica.
    ---
    tags:
      - Ordenes
    security:
      - Bearer: []
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID de la orden
    responses:
      200:
        description: Detalles de la orden encontrados
      401:
        description: Token faltante o inválido
      404:
        description: Orden no encontrada
    """
    orden = Orden.query.get_or_404(id)
    return jsonify(orden.to_dict()), 200
