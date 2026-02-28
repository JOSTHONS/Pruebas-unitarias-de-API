# run.py
from app import create_app, db

app = create_app()

if __name__ == "__main__":
    # with app.app_context() crea el contexto de aplicación necesario
    with app.app_context():
        from app.models.estudiante import Estudiante
        from app.models.materia import Materia
        from app.models.calificacion import Calificacion
        from app.models.usuario import Usuario
        db.create_all()  # Crea las tablas si no existen
        print("[OK] Tablas creadas correctamente")
    
    print("[RUNNING] Servidor iniciado en http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)

#http://localhost:5000/apidocs/