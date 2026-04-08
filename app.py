from flask import Flask, jsonify
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from flask_cors import CORS
from flasgger import Swagger
from models import db, Usuario
from config import config
from auth import auth_bp
from nasa import nasa_bp
import os

def create_app(config_name='development'):
    """Factory function para crear la aplicación Flask"""
    
    app = Flask(__name__)
    
    # Cargar configuración
    app.config.from_object(config[config_name])
    
    # Inicializar Swagger/OpenAPI
    swagger = Swagger(app, template={
        "swagger": "2.0",
        "info": {
            "title": "NASA APOD API",
            "description": "API REST para consultar imágenes astronómicas del día desde NASA APOD",
            "version": "1.0.0",
            "contact": {
                "email": "info@nasaapod.local"
            }
        },
        "basePath": "/",
        "schemes": ["http", "https"],
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "Ingresa el token JWT con el prefijo 'Bearer '"
            }
        }
    })
    
    # Inicializar extensiones
    db.init_app(app)
    JWTManager(app)
    CORS(app)
    
    # Registrar blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(nasa_bp)
    
    # Crear contexto de aplicación para inicializar base de datos
    with app.app_context():
        db.create_all()
    
    # Ruta de bienvenida - SIN AUTENTICACIÓN REQUERIDA
    @app.route('/', methods=['GET'])
    def inicio():
        return jsonify({
            'mensaje': 'Bienvenido a la NASA APOD API!',
            'versión': '1.0.0',
            'documentación': {
                'swagger_ui': 'http://localhost:5000/apidocs/',
                'swagger_json': 'http://localhost:5000/apidocs.json'
            },
            'opciones_disponibles': {
                'autenticación': {
                    'POST /auth/login': 'Iniciar sesión',
                    'POST /auth/register': 'Registrar nuevo usuario',
                    'GET /auth/demo-token': 'Obtener token de demostración'
                },
                'nasa_apod': {
                    'GET /api/apod': 'Obtener imagen del día (con parámetro ?date=YYYY-MM-DD)',
                    'GET /api/apod?date=2026-03-04': 'Ejemplo con fecha específica'
                },
                'favoritos': {
                    'POST /api/favoritos': 'Guardar imagen como favorita',
                    'GET /api/favoritos': 'Listar todos tus favoritos',
                    'DELETE /api/favoritos/<id>': 'Eliminar un favorito'
                },
                'historial': {
                    'GET /api/historial': 'Ver tu historial de búsquedas',
                    'GET /api/historial?limit=10': 'Limitar últimas 10 búsquedas',
                    'DELETE /api/historial': 'Limpiar todo el historial'
                }
            }
        }), 200
    
    # Ruta sin autenticación - para usuarios no logueados
    @app.route('/login', methods=['GET'])
    def pagina_login():
        return jsonify({
            'mensaje': 'Debes autenticarte para acceder a la API',
            'instrucciones': 'Sigue estos pasos:',
            'paso_1': 'POST /auth/login con tu usuario y contraseña',
            'paso_2': 'O usa GET /auth/demo-token para obtener token de demo',
            'paso_3': 'Luego accede a GET / con el token en Authorization header'
        }), 401
    
    # Manejador de errores
    @app.errorhandler(404)
    def no_encontrado(error):
        return jsonify({'mensaje': 'Endpoint no encontrado'}), 404
    
    @app.errorhandler(500)
    def error_servidor(error):
        return jsonify({'mensaje': 'Error interno del servidor'}), 500
    
    @app.errorhandler(401)
    def no_autorizado(error):
        return jsonify({'mensaje': 'Token inválido o expirado'}), 401
    
    return app

if __name__ == '__main__':
    app = create_app(os.getenv('FLASK_ENV', 'development'))
    app.run(debug=True, host='0.0.0.0', port=5000)
