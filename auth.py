from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, decode_token
from models import db, Usuario
from datetime import datetime

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Registrar un nuevo usuario
    ---
    tags:
      - Autenticación
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: "mi_usuario"
              description: Nombre de usuario único
            email:
              type: string
              example: "usuario@example.com"
              description: Email válido y único
            password:
              type: string
              example: "mi_contraseña_segura"
              description: Contraseña (mínimo 6 caracteres)
          required:
            - username
            - email
            - password
    responses:
      201:
        description: Usuario registrado exitosamente
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Usuario registrado exitosamente"
            usuario:
              type: object
              properties:
                id:
                  type: integer
                username:
                  type: string
                email:
                  type: string
                fecha_registro:
                  type: string
                  format: date-time
      400:
        description: Faltan datos requeridos
      409:
        description: Usuario o email ya existe
      500:
        description: Error interno del servidor
    """
    try:
        data = request.get_json()
        
        # Validar datos requeridos
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'mensaje': 'Faltan datos requeridos: username, email, password'}), 400
        
        # Verificar si el usuario ya existe
        if Usuario.query.filter_by(username=data['username']).first():
            return jsonify({'mensaje': 'El nombre de usuario ya existe'}), 409
        
        if Usuario.query.filter_by(email=data['email']).first():
            return jsonify({'mensaje': 'El email ya está registrado'}), 409
        
        # Crear nuevo usuario
        nuevo_usuario = Usuario(
            username=data['username'],
            email=data['email']
        )
        nuevo_usuario.establecer_password(data['password'])
        
        # Guardar en base de datos
        db.session.add(nuevo_usuario)
        db.session.commit()
        
        return jsonify({
            'mensaje': 'Usuario registrado exitosamente',
            'usuario': nuevo_usuario.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'mensaje': f'Error en el servidor: {str(e)}'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Iniciar sesión y obtener token JWT
    ---
    tags:
      - Autenticación
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              example: "mi_usuario"
              description: Nombre de usuario registrado
            password:
              type: string
              example: "mi_contraseña_segura"
              description: Contraseña del usuario
          required:
            - username
            - password
    responses:
      200:
        description: Inicio de sesión exitoso - Token listo para usar
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Inicio de sesión exitoso"
            access_token:
              type: string
              example: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
              description: Token JWT válido por 1 hora - Cópialo para usarlo en endpoints protegidos
            token_type:
              type: string
              example: "Bearer"
              description: Tipo de token
            expires_in:
              type: string
              example: "1 hour"
              description: Tiempo de expiración del token
            usuario:
              type: object
              properties:
                id:
                  type: integer
                username:
                  type: string
                email:
                  type: string
                fecha_registro:
                  type: string
                  format: date-time
            instrucciones:
              type: object
              properties:
                paso_1:
                  type: string
                  example: "Copia el valor completo de 'access_token'"
                paso_2:
                  type: string
                  example: "Click en el botón 'Authorize' (arriba a la derecha en Swagger)"
                paso_3:
                  type: string
                  example: "Pega: Bearer [tu_token]"
                paso_4:
                  type: string
                  example: "Ya puedes usar todos los endpoints protegidos (/api/apod, /api/favoritos, etc)"
      400:
        description: Faltan datos (username o password)
      401:
        description: Usuario o contraseña incorrectos
      500:
        description: Error interno del servidor
    """
    try:
        data = request.get_json()
        
        # Validar datos requeridos
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'mensaje': 'Faltan datos: username y password'}), 400
        
        # Buscar usuario
        usuario = Usuario.query.filter_by(username=data['username']).first()
        
        if not usuario or not usuario.verificar_password(data['password']):
            return jsonify({'mensaje': 'Usuario o contraseña incorrectos'}), 401
        
        # Crear token JWT - usar string del user_id
        access_token = create_access_token(identity=str(usuario.id))
        
        return jsonify({
            'mensaje': 'Inicio de sesión exitoso',
            'access_token': access_token,
            'token_type': 'Bearer',
            'expires_in': '1 hour',
            'usuario': usuario.to_dict(),
            'instrucciones': {
                'paso_1': 'Copia el valor completo de "access_token"',
                'paso_2': 'Click en el botón "Authorize" (arriba a la derecha en Swagger)',
                'paso_3': 'Pega en el campo: Bearer ' + access_token[:20] + '...',
                'paso_4': 'Ya puedes usar endpoints protegidos: /api/apod, /api/favoritos, /api/historial'
            }
        }), 200
        
    except Exception as e:
        return jsonify({'mensaje': f'Error en el servidor: {str(e)}'}), 500
