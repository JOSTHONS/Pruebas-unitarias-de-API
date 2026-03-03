# app/routes/auth.py
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app import db
from app.models.usuario import Usuario
from datetime import timedelta

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route("/registro", methods=["POST"])
def registro():
    """Registra un nuevo usuario en el sistema.
    ---
    tags:
      - Autenticación
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [username, email, password]
          properties:
            username:
              type: string
              example: "profe_juan"
            email:
              type: string
              example: "juan@escuela.edu"
            password:
              type: string
              example: "secreta123"
            rol:
              type: string
              example: "docente"
    responses:
      201:
        description: Usuario creado exitosamente
      409:
        description: El username ya está en uso
    """
    datos = request.get_json()
    
    if getattr(Usuario.query.filter_by(username=datos.get("username")), "first", lambda: None)():
        return jsonify({"error": "El username ya está en uso"}), 409
    
    usuario = Usuario(
        username=datos["username"],
        email=datos["email"],
        rol=datos.get("rol", "docente")
    )
    usuario.set_password(datos["password"])  # Hashea la contraseña
    
    db.session.add(usuario)
    db.session.commit()
    return jsonify({"mensaje": "Usuario creado", "id": usuario.id}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    """Autentica al usuario y devuelve un token JWT.
    ---
    tags:
      - Autenticación
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [username, password]
          properties:
            username:
              type: string
              example: "profe_juan"
            password:
              type: string
              example: "secreta123"
    responses:
      200:
        description: Login exitoso, devuelve el token JWT
      401:
        description: Credenciales inválidas
    """
    datos = request.get_json()
    usuario = getattr(Usuario.query.filter_by(username=datos.get("username")), "first", lambda: None)()
    
    # Verificar credenciales
    if not usuario or not usuario.check_password(datos.get("password")):
        return jsonify({"error": "Credenciales inválidas"}), 401
    
    # Crear token con 24 horas de duración (el identity DEBE ser un string)
    token = create_access_token(
        identity=str(usuario.id),
        expires_delta=timedelta(hours=24)
    )
    
    return jsonify({
        "token": token,
        "tipo": "Bearer",
        "expira_en": "24 horas",
        "usuario": {"id": usuario.id, "username": usuario.username, "rol": usuario.rol}
    }), 200

@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()  # ← Este decorador protege la ruta; requiere token válido
def perfil():
    """Ruta protegida: solo accesible con token JWT válido.
    ---
    tags:
      - Autenticación
    security:
      - Bearer: []
    responses:
      200:
        description: Datos del perfil del usuario autenticado
      401:
        description: Token faltante o inválido
    """
    # get_jwt_identity() extrae el string de identity que guardamos (el id)
    usuario_id = get_jwt_identity()
    usuario = Usuario.query.get(usuario_id)
    
    return jsonify({
        "usuario": usuario.username, 
        "rol": usuario.rol,
        "email": usuario.email
    }), 200

@auth_bp.route("/admin/usuarios/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_usuario_admin(id):
    """Ruta protegida por rol: solo admin."""
    # En un sistema real extraemos el rol del token de esta manera:
    usuario_id = get_jwt_identity()
    usuario = Usuario.query.get(usuario_id)
    
    if not usuario or usuario.rol != "admin":
        return jsonify({"error": "Acceso denegado, solo administradores"}), 403
        
    usuario_a_eliminar = Usuario.query.get_or_404(id)
    db.session.delete(usuario_a_eliminar)
    db.session.commit()
    return jsonify({"mensaje": "Usuario eliminado"}), 200
