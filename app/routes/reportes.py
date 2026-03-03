# app/routes/reportes.py
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.orden import Orden
from app.models.detalle_orden import DetalleOrden
from app.models.producto import Producto
from sqlalchemy import func, extract
from datetime import datetime

reportes_bp = Blueprint('reportes', __name__, url_prefix='/api/reportes')

@reportes_bp.route("/ventas", methods=["GET"])
@jwt_required()
def reporte_ventas():
    """Genera un reporte de ventas del mes y año especificados.
    ---
    tags:
      - Reportes
    security:
      - Bearer: []
    parameters:
      - name: mes
        in: query
        type: integer
        description: Mes del reporte (por defecto el actual)
      - name: anio
        in: query
        type: integer
        description: Año del reporte (por defecto el actual)
    responses:
      200:
        description: Reporte analítico devuelto correctamente
      401:
        description: Token faltante o inválido
    """
    mes = request.args.get("mes", datetime.now().month, type=int)
    anio = request.args.get("anio", datetime.now().year, type=int)
    
    from flask_jwt_extended import get_jwt_identity
    from app.models.usuario import Usuario
    current_user_id = get_jwt_identity()
    usuario = Usuario.query.get(current_user_id)
    if not usuario or usuario.rol != "admin":
        return jsonify({"error": "Acceso denegado"}), 403

    # Consulta con agregaciones SQL para las ordenes
    resultado = db.session.query(
        func.count(Orden.id).label("total_ordenes"),
        func.sum(Orden.total).label("ingresos_totales"),
        func.avg(Orden.total).label("ticket_promedio")
    ).filter(
        extract("month", Orden.fecha) == mes,
        extract("year", Orden.fecha) == anio
    ).first()
    
    # Top 5 productos más vendidos usando JOIN
    top_productos = db.session.query(
        Producto.nombre,
        func.sum(DetalleOrden.cantidad).label("unidades"),
        func.sum(DetalleOrden.cantidad * DetalleOrden.precio_unitario).label("revenue")
    ).join(DetalleOrden).join(Orden).filter(
        extract("month", Orden.fecha) == mes,
        extract("year", Orden.fecha) == anio
    ).group_by(Producto.nombre).order_by(func.sum(DetalleOrden.cantidad).desc()).limit(5).all()
    
    return jsonify({
        "periodo": f"{mes:02d}/{anio}",
        "resumen": {
            "total_ordenes": resultado.total_ordenes or 0,
            "ingresos": float(resultado.ingresos_totales or 0),
            "ticket_promedio": float(resultado.ticket_promedio or 0)
        },
        "top_productos": [
            {
                "producto": p.nombre, 
                "unidades": int(p.unidades) if p.unidades else 0, 
                "revenue": float(p.revenue) if p.revenue else 0
            }
            for p in top_productos
        ]
    }), 200
