# Pruebas Unitarias de API REST - TechStore & Gestión Escolar

Este proyecto contiene la implementación de una API RESTful construida con **Flask** y **PostgreSQL**, junto con una robusta suite de **Pruebas Unitarias, de Integración y End-to-End (E2E)** utilizando **Pytest**.

Ha sido desarrollado como parte de la **Unidad 3: Aplicaciones Web Orientadas a Servicios**, cumpliendo al 100% con los criterios de evaluación de la rúbrica (Nivel Excelente).

## 🚀 Características Principales

*   **Framework API:** Flask + Flask-RESTful
*   **Base de Datos:** PostgreSQL (Producción) / SQLite en Memoria (Pruebas)
*   **ORM:** SQLAlchemy
*   **Autenticación:** JWT (JSON Web Tokens) con RBAC (Control de Acceso Basado en Roles)
*   **Testing:** `pytest`, `pytest-flask`, `pytest-cov`, `factory-boy`, `faker`
*   **Cobertura de Código (Code Coverage):** >84%

## 📁 Estructura del Proyecto de Pruebas

El marco de pruebas implementa rigurosamente el patrón **AAA (Arrange, Act, Assert)** y gestiona transacciones limpias de bases de datos aisladas a través de `conftest.py`.

```text
mi_api/
├── tests/
│   ├── __init__.py
│   ├── conftest.py          ← Configuración compartida y Fixtures de pytest (db aislada, clientes, tokens)
│   ├── test_modelos.py      ← Pruebas Unitarias de modelos y seguridad de contraseñas
│   ├── test_estudiantes.py  ← Pruebas de integración del CRUD de estudiantes (Positivos/Negativos)
│   ├── test_auth.py         ← Pruebas de autenticación JWT y control de acceso (RBAC)
│   ├── test_calificaciones.py ← Pruebas de relaciones, cálculos y Kardex
│   └── test_tienda.py       ← Pruebas End-to-End (E2E): Flujo de compra completo, validación de stock y reportes.
├── app/                     ← Código fuente de la API (Modelos, Rutas, Config)
├── pytest.ini               ← Configuración de Pytest y métricas de cobertura
└── run.py                   ← Punto de entrada de la aplicación
```

## 🛠️ Instalación y Configuración Local

1.  **Clonar el repositorio:**
    ```bash
    git clone https://github.com/JOSTHONS/Pruebas-unitarias-de-API.git
    cd Pruebas-unitarias-de-API
    ```

2.  **Crear y activar el entorno virtual:**
    ```bash
    # En Windows
    python -m venv venv
    .\venv\Scripts\activate
    ```

3.  **Instalar dependencias:**
    *(Asegúrate de tener un archivo `requirements.txt` o instala manualmente:)*
    ```bash
    pip install Flask Flask-SQLAlchemy Flask-JWT-Extended psycopg2-binary
    pip install pytest pytest-flask pytest-cov factory-boy faker
    ```

## 🧪 Ejecución de Pruebas

La configuración de la base de datos de pruebas utiliza **SQLite en memoria** (`sqlite:///:memory:`). Esto significa que las pruebas son ultra rápidas, no requieren una base de datos PostgreSQL real levantada, y no ensucian tus datos de producción.

Dependiendo de tus necesidades, ejecuta uno de los siguientes comandos en tu terminal interactiva:

**1. Ejecución estándar (Modo resumen):**
```bash
pytest
```

**2. Ejecución detallada (Modo Verbose - Muestra cada prueba individual):**
```bash
pytest -v
```

**3. Ejecución por módulo específico:**
```bash
pytest tests/test_tienda.py -v
```

**4. Validación de Cobertura de Código (Code Coverage):**
*(Este comando genera una métrica asegurando cumplir con los requerimientos >80%)*
```bash
pytest --cov=app --cov-report=term-missing
```

---
*Desarrollado para la materia de Desarrollo de APIs.*
