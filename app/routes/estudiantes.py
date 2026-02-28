# app/routes/estudiantes.py
from flask import Blueprint, jsonify, request
from app import db
from app.models.estudiante import Estudiante

estudiantes_bp = Blueprint('estudiantes', __name__, url_prefix='/api/estudiantes')

# ─────── CREATE: POST /api/estudiantes ────────────────────────────────
@estudiantes_bp.route("", methods=["POST"])
def crear_estudiante():
    """Crea un nuevo estudiante.
    ---
    tags:
      - Estudiantes
    parameters:
      - in: body
        name: body
        schema:
          type: object
          properties:
            matricula:
              type: string
              example: "ITIC2024005"
            nombre:
              type: string
              example: "Juan"
            apellido:
              type: string
              example: "Perez"
            email:
              type: string
              example: "juan.perez@universidad.edu.mx"
            carrera:
              type: string
              example: "ITIC"
            semestre:
              type: integer
              example: 1
    responses:
      201:
        description: Estudiante creado exitosamente
      400:
        description: Error de validación o datos faltantes
      409:
        description: La matrícula ya está registrada
    """
    datos = request.get_json()
    
    if not datos:
        return jsonify({"error": "No se enviaron datos"}), 400
    
    campos_requeridos = ["matricula", "nombre", "apellido", "email", "carrera"]
    for campo in campos_requeridos:
        if campo not in datos:
            return jsonify({"error": f"El campo {campo} es requerido"}), 400
    
    if Estudiante.query.filter_by(matricula=datos["matricula"]).first():
        return jsonify({"error": "La matrícula ya está registrada"}), 409
    
    nuevo = Estudiante(
        matricula=datos["matricula"],
        nombre=datos["nombre"],
        apellido=datos["apellido"],
        email=datos["email"],
        carrera=datos["carrera"],
        semestre=datos.get("semestre", 1)
    )
    
    db.session.add(nuevo)
    db.session.commit()
    
    return jsonify({
        "mensaje": "Estudiante creado exitosamente",
        "estudiante": nuevo.to_dict()
    }), 201

# ─────── READ ALL: GET /api/estudiantes ──────────────────────────────
@estudiantes_bp.route("", methods=["GET"])
def obtener_estudiantes():
    """Obtiene la lista de todos los estudiantes.
    ---
    tags:
      - Estudiantes
    parameters:
      - name: carrera
        in: query
        type: string
        description: Filtrar estudiantes por carrera
      - name: pagina
        in: query
        type: integer
        description: Número de página
      - name: por_pagina
        in: query
        type: integer
        description: Resultados por página
    responses:
      200:
        description: Lista paginada de estudiantes
    """
    carrera = request.args.get("carrera")
    pagina = request.args.get("pagina", 1, type=int)
    por_pagina = request.args.get("por_pagina", 10, type=int)
    
    query = Estudiante.query.filter_by(activo=True)
    if carrera:
        query = query.filter_by(carrera=carrera)
    
    paginacion = query.paginate(page=pagina, per_page=por_pagina)
    
    return jsonify({
        "total": paginacion.total,
        "paginas": paginacion.pages,
        "pagina_actual": pagina,
        "por_pagina": por_pagina,
        "estudiantes": [e.to_dict() for e in paginacion.items]
    }), 200

# ─────── READ ONE: GET /api/estudiantes/<id> ──────────────────────────
@estudiantes_bp.route("/<int:id>", methods=["GET"])
def obtener_estudiante(id):
    """Obtiene un estudiante por su ID.
    ---
    tags:
      - Estudiantes
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID único del estudiante
    responses:
      200:
        description: Estudiante encontrado
      404:
        description: Estudiante no encontrado
    """
    estudiante = Estudiante.query.get_or_404(id, description="Estudiante no encontrado")
    return jsonify(estudiante.to_dict()), 200

# ─────── UPDATE: PUT /api/estudiantes/<id> ────────────────────────────
@estudiantes_bp.route("/<int:id>", methods=["PUT"])
def actualizar_estudiante(id):
    """Actualiza los datos de un estudiante existente.
    ---
    tags:
      - Estudiantes
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID único del estudiante a actualizar
      - in: body
        name: body
        schema:
          type: object
          properties:
            nombre:
              type: string
              example: "María"
            apellido:
              type: string
              example: "Gómez"
            email:
              type: string
              example: "maria.gomez@universidad.edu.mx"
            carrera:
              type: string
              example: "ISIC"
            semestre:
              type: integer
              example: 2
    responses:
      200:
        description: Estudiante actualizado exitosamente
      404:
        description: Estudiante no encontrado
    """
    estudiante = Estudiante.query.get_or_404(id)
    datos = request.get_json()
    
    if "nombre" in datos: estudiante.nombre = datos["nombre"]
    if "apellido" in datos: estudiante.apellido = datos["apellido"]
    if "email" in datos: estudiante.email = datos["email"]
    if "carrera" in datos: estudiante.carrera = datos["carrera"]
    if "semestre" in datos: estudiante.semestre = datos["semestre"]
    
    db.session.commit()
    return jsonify({"mensaje": "Actualizado", "estudiante": estudiante.to_dict()}), 200

# ─────── DELETE: DELETE /api/estudiantes/<id> ─────────────────────────
@estudiantes_bp.route("/<int:id>", methods=["DELETE"])
def eliminar_estudiante(id):
    """Eliminación LÓGICA: marca como inactivo el estudiante.
    ---
    tags:
      - Estudiantes
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID único del estudiante a desactivar
    responses:
      200:
        description: Estudiante desactivado exitosamente (borrado lógico)
      404:
        description: Estudiante no encontrado
    """
    estudiante = Estudiante.query.get_or_404(id)
    estudiante.activo = False
    db.session.commit()
    return jsonify({"mensaje": f"Estudiante {estudiante.matricula} desactivado"}), 200
