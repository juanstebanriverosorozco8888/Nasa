"""
Script para inicializar la base de datos con datos de prueba
"""
from app import create_app
from models import db, Usuario

def init_db():
    """Inicializar la base de datos y crear tablas"""
    app = create_app('development')
    
    with app.app_context():
        # Crear todas las tablas
        print("Creando tablas de la base de datos...")
        db.create_all()
        print("✓ Tablas creadas exitosamente")
        
        # Opcionalmente crear un usuario de prueba
        usuario_existe = Usuario.query.filter_by(username='demo').first()
        if not usuario_existe:
            print("\nCreando usuario de prueba...")
            usuario = Usuario(
                username='demo',
                email='demo@example.com'
            )
            usuario.establecer_password('demo123')
            db.session.add(usuario)
            db.session.commit()
            print("✓ Usuario de prueba creado:")
            print(f"  - Username: demo")
            print(f"  - Password: demo123")
            print(f"  - Email: demo@example.com")
        else:
            print("\n✓ Usuario de prueba ya existe")
        
        print("\n" + "="*50)
        print("Base de datos inicializada correctamente")
        print("="*50)

if __name__ == '__main__':
    init_db()
