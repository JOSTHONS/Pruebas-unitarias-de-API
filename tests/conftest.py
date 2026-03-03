# tests/conftest.py
import pytest
from app import create_app, db as _db
from app.models.estudiante import Estudiante
from app.models.usuario import Usuario
from app.config import TestingConfig  # Crearemos esta clase abajo


# ─── Fixture: Aplicación de prueba ───────────────────────────────────
@pytest.fixture(scope="session")
def app():
    """
    Crea la aplicación Flask en modo de pruebas.
    scope="session" significa que se crea UNA VEZ para toda la sesión,
    lo que hace las pruebas más rápidas.
    """
    app = create_app(TestingConfig)
    yield app  # yield en lugar de return: permite limpieza posterior


# ─── Fixture: Base de datos ──────────────────────────────────────────
@pytest.fixture(scope="function", autouse=True)
def db(app):
    """
    Crea las tablas en la BD de prueba (SQLite en memoria) para CADA prueba.
    Garantiza aislamiento perfecto (estado 0 en cada test).
    """
    with app.app_context():
        _db.drop_all()
        _db.create_all()  # Crear todas las tablas vacías
        
        yield _db
        
        _db.session.remove()
        _db.drop_all()    # Limpiar al terminar la prueba

# ─── Fixture: Sesión de BD por compatibilidad ─────────────────────────
@pytest.fixture(scope="function")
def session(db):
    """
    Provee db.session a las pruebas que lo necesiten explícitamente.
    """
    yield db.session


# ─── Fixture: Cliente HTTP de prueba ─────────────────────────────────
@pytest.fixture(scope="function")
def client(app):
    """
    Cliente HTTP que simula peticiones a la API.
    Con él podemos hacer GET, POST, PUT, DELETE sin levantar el servidor.
    """
    return app.test_client()


# ─── Fixture: Estudiante de prueba ───────────────────────────────────
@pytest.fixture
def estudiante_data():
    """Datos válidos de un estudiante para reutilizar en pruebas."""
    return {
        "matricula": "TEST001",
        "nombre": "Carlos",
        "apellido": "Ramírez",
        "email": "carlos@test.edu.mx",
        "carrera": "ITIC",
        "semestre": 5
    }


# ─── Fixture: Token JWT de prueba ────────────────────────────────────
@pytest.fixture
def auth_headers(client):
    """
    Genera un token JWT válido para pruebas de rutas protegidas.
    Registra un usuario, hace login y devuelve los headers listos.
    """
    client.post("/api/auth/registro", json={
        "username": "docente_test", "email": "doc@test.mx",
        "password": "Password123!", "rol": "docente"
    })
    resp = client.post("/api/auth/login", json={
        "username": "docente_test", "password": "Password123!"
    })
    token = resp.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}
