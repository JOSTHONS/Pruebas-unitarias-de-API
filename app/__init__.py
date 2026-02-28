# app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flasgger import Swagger
from .config import DevelopmentConfig

# Crear la instancia de SQLAlchemy (el ORM)
db = SQLAlchemy()

def create_app(config=DevelopmentConfig):
    """
    Patrón Application Factory: crea y configura la app Flask.
    """
    app = Flask(__name__)
    
    # Cargar configuración
    app.config.from_object(config)
    
    # Inicializar extensiones con la app
    db.init_app(app)
    CORS(app)  # Permite peticiones desde otros dominios (ej. React)
    jwt = JWTManager(app)  # Inicializar JWT
    
    # Inicializar Swagger para la documentación de la API
    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": 'apispec_1',
                "route": '/apispec_1.json',
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/apidocs/"
    }
    swagger = Swagger(app, config=swagger_config)
    
    # Registrar rutas (blueprints)
    from .routes import main_bp
    from .routes.estudiantes import estudiantes_bp
    from .routes.calificaciones import cal_bp
    from .routes.auth import auth_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(estudiantes_bp)
    app.register_blueprint(cal_bp)
    app.register_blueprint(auth_bp)
    
    # Boss Level Routes (TechStore API)
    from .routes.categorias import categorias_bp
    from .routes.productos import productos_bp
    from .routes.clientes import clientes_bp
    from .routes.ordenes import ordenes_bp
    from .routes.reportes import reportes_bp
    
    app.register_blueprint(categorias_bp)
    app.register_blueprint(productos_bp)
    app.register_blueprint(clientes_bp)
    app.register_blueprint(ordenes_bp)
    app.register_blueprint(reportes_bp)
    
    return app
