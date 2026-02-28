# app/routes/productos.py
from flask import Blueprint, jsonify, request
from app import db
from app.models.producto import Producto
from app.models.categoria import Categoria

productos_bp = Blueprint('productos', __name__, url_prefix='/api/productos')

@productos_bp.route("", methods=["GET"])
def obtener_productos():
    """
    Obtiene todos los productos activos. Permite filtros y búsquedas.
    ---
    tags:
      - Productos
    parameters:
      - name: busqueda
        in: query
        type: string
        description: Búsqueda por nombre o descripción
      - name: categoria_id
        in: query
        type: integer
        description: Filtrar por ID de categoría
      - name: min_precio
        in: query
        type: number
        description: Precio mínimo
      - name: max_precio
        in: query
        type: number
        description: Precio máximo
    responses:
      200:
        description: Lista de productos encontrados
    """
    query = Producto.query.filter_by(activo=True)
    
    # Filtros de búsqueda (Boss Level Requirement)
    busqueda = request.args.get("busqueda")
    if busqueda:
        # Busca en nombre O descripcion (ilike ignora mayus/minus en postgres)
        query = query.filter((Producto.nombre.ilike(f"%{busqueda}%")) | (Producto.descripcion.ilike(f"%{busqueda}%")))
        
    categoria_id = request.args.get("categoria_id", type=int)
    if categoria_id:
        query = query.filter_by(categoria_id=categoria_id)
        
    min_precio = request.args.get("min_precio", type=float)
    if min_precio is not None:
        query = query.filter(Producto.precio >= min_precio)
        
    max_precio = request.args.get("max_precio", type=float)
    if max_precio is not None:
        query = query.filter(Producto.precio <= max_precio)

    productos = query.all()
    return jsonify([p.to_dict() for p in productos]), 200

@productos_bp.route("/<int:id>", methods=["GET"])
def obtener_producto(id):
    """
    Obtiene un producto por su ID.
    ---
    tags:
      - Productos
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID del producto
    responses:
      200:
        description: Detalles del producto
      404:
        description: Producto no encontrado
    """
    producto = Producto.query.get_or_404(id)
    return jsonify(producto.to_dict()), 200

@productos_bp.route("", methods=["POST"])
def crear_producto():
    """
    Crea un nuevo producto en el catálogo.
    ---
    tags:
      - Productos
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [sku, nombre, precio]
          properties:
            sku:
              type: string
              example: "LAP-001"
            nombre:
              type: string
              example: "Laptop Gamer Xtreme"
            descripcion:
              type: string
              example: "16GB RAM, RTX 3060, 1TB SSD"
            precio:
              type: number
              example: 15499.50
            stock:
              type: integer
              example: 15
            categoria_id:
              type: integer
              example: 1
    responses:
      201:
        description: Producto creado con éxito
      400:
        description: Faltan datos o el SKU ya existe
    """
    datos = request.get_json()
    
    campos_req = ["sku", "nombre", "precio"]
    if not all(c in datos for c in campos_req):
        return jsonify({"error": "sku, nombre y precio son obligatorios"}), 400

    if getattr(Producto.query.filter_by(sku=datos.get("sku")), "first", lambda: None)():
        return jsonify({"error": "El SKU ya existe"}), 400

    nuevo = Producto(
        sku=datos["sku"],
        nombre=datos["nombre"],
        descripcion=datos.get("descripcion", ""),
        precio=datos["precio"],
        stock=datos.get("stock", 0),
        categoria_id=datos.get("categoria_id")
    )
    db.session.add(nuevo)
    db.session.commit()
    
    return jsonify(nuevo.to_dict()), 201

@productos_bp.route("/<int:id>", methods=["PUT"])
def actualizar_producto(id):
    """
    Actualiza la información (o el stock) de un producto.
    ---
    tags:
      - Productos
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID del producto a actualizar
      - in: body
        name: body
        schema:
          type: object
          properties:
            precio:
              type: number
              example: 14999.00
            stock:
              type: integer
              example: 12
    responses:
      200:
        description: Producto actualizado
      404:
        description: Producto no encontrado
    """
    producto = Producto.query.get_or_404(id)
    datos = request.get_json()

    if "nombre" in datos: producto.nombre = datos["nombre"]
    if "descripcion" in datos: producto.descripcion = datos["descripcion"]
    if "precio" in datos: producto.precio = datos["precio"]
    if "stock" in datos: producto.stock = datos["stock"]
    if "categoria_id" in datos: producto.categoria_id = datos["categoria_id"]

    db.session.commit()
    return jsonify({"mensaje": "Actualizado", "producto": producto.to_dict()}), 200

@productos_bp.route("/<int:id>", methods=["DELETE"])
def eliminar_producto(id):
    """
    Borrado lógico de un producto (lo marca como inactivo).
    ---
    tags:
      - Productos
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID del producto
    responses:
      200:
        description: Producto desactivado exitosamente
      404:
        description: Producto no encontrado
    """
    producto = Producto.query.get_or_404(id)
    producto.activo = False
    db.session.commit()
    return jsonify({"mensaje": f"Producto {producto.sku} dado de baja (borrado lógico)"}), 200
