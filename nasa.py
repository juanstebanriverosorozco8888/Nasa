from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Usuario, Favorito, Historial
import requests
from datetime import datetime
import urllib3

# Desactivar advertencias de SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

nasa_bp = Blueprint('nasa', __name__, url_prefix='/api')

@nasa_bp.route('/apod', methods=['GET'])
@jwt_required()
def obtener_apod():
    """
    Obtener imagen astronómica del día de NASA APOD
    ---
    tags:
      - NASA APOD
    security:
      - Bearer: []
    parameters:
      - in: query
        name: date
        type: string
        format: date
        required: false
        example: "2026-03-04"
        description: Fecha en formato YYYY-MM-DD (opcional). Si no se proporciona, obtiene el día actual
    responses:
      200:
        description: Imagen obtenida exitosamente
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Imagen del día obtenida exitosamente"
            datos:
              type: object
              properties:
                titulo:
                  type: string
                fecha:
                  type: string
                  format: date
                url_imagen:
                  type: string
                url_hd:
                  type: string
                explicacion:
                  type: string
                copyright:
                  type: string
                media_type:
                  type: string
      401:
        description: Token inválido o expirado
      503:
        description: Error de conexión con la API de NASA
      504:
        description: Tiempo agotado en la solicitud
    """
    try:
        user_id = int(get_jwt_identity())
        
        # Obtener parámetro de fecha si se proporciona
        fecha = request.args.get('date')
        
        # Preparar parámetros para la API de NASA
        params = {
            'api_key': current_app.config['NASA_API_KEY']
        }
        
        if fecha:
            params['date'] = fecha
        
        # Crear sesión con configuración mejorada
        session = requests.Session()
        session.keep_alive = False
        
        # Realizar llamada a la API de NASA con timeout aumentado
        response = session.get(
            current_app.config['NASA_API_URL'], 
            params=params, 
            timeout=60,  # Aumentado de 10 a 60 segundos
            verify=False  # Desactivar verificación SSL
        )
        
        if response.status_code != 200:
            return jsonify({
                'mensaje': 'Error al consultar la API de NASA',
                'error': response.json() if response.text else 'Sin detalles',
                'status_code': response.status_code
            }), response.status_code
        
        datos_nasa = response.json()
        
        # Registrar en historial
        historial = Historial(
            fecha_imagen=datos_nasa.get('date'),
            titulo=datos_nasa.get('title'),
            url_imagen=datos_nasa.get('url'),
            user_id=user_id
        )
        db.session.add(historial)
        db.session.commit()
        
        return jsonify({
            'mensaje': 'Imagen del día obtenida exitosamente',
            'datos': {
                'titulo': datos_nasa.get('title'),
                'fecha': datos_nasa.get('date'),
                'url_imagen': datos_nasa.get('url'),
                'url_hd': datos_nasa.get('hdurl'),
                'explicacion': datos_nasa.get('explanation'),
                'copyright': datos_nasa.get('copyright'),
                'media_type': datos_nasa.get('media_type')
            }
        }), 200
        
    except requests.exceptions.Timeout:
        return jsonify({'mensaje': 'Tiempo agotado en la solicitud a NASA. Intenta más tarde'}), 504
    except requests.exceptions.ConnectionError as e:
        return jsonify({'mensaje': f'Error de conexión: {str(e)}'}), 503
    except requests.exceptions.RequestException as e:
        return jsonify({'mensaje': f'Error en la solicitud: {str(e)}'}), 503
    except Exception as e:
        db.session.rollback()
        return jsonify({'mensaje': f'Error en el servidor: {str(e)}'}), 500

@nasa_bp.route('/favoritos', methods=['POST'])
@jwt_required()
def guardar_favorito():
    """
    Guardar una imagen como favorita
    ---
    tags:
      - Favoritos
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            titulo:
              type: string
              example: "Spiral Galaxy NGC 1232"
            fecha:
              type: string
              format: date
              example: "2026-03-04"
            url_imagen:
              type: string
              example: "https://apod.nasa.gov/apod/image/..."
            explicacion:
              type: string
              example: "Una hermosa galaxia espiral..."
          required:
            - titulo
            - fecha
            - url_imagen
    responses:
      201:
        description: Favorito guardado exitosamente
        schema:
          type: object
          properties:
            mensaje:
              type: string
            favorito:
              type: object
      400:
        description: Faltan datos requeridos
      401:
        description: Token inválido
      500:
        description: Error interno
    """
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        # Validar datos requeridos
        if not data or not data.get('titulo') or not data.get('fecha') or not data.get('url_imagen'):
            return jsonify({'mensaje': 'Faltan datos: titulo, fecha, url_imagen'}), 400
        
        # Crear nuevo favorito
        favorito = Favorito(
            titulo=data['titulo'],
            fecha=data['fecha'],
            url_imagen=data['url_imagen'],
            explicacion=data.get('explicacion'),
            user_id=user_id
        )
        
        db.session.add(favorito)
        db.session.commit()
        
        return jsonify({
            'mensaje': 'Favorito guardado exitosamente',
            'favorito': favorito.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'mensaje': f'Error en el servidor: {str(e)}'}), 500

@nasa_bp.route('/favoritos', methods=['GET'])
@jwt_required()
def listar_favoritos():
    """
    Obtener lista de favoritos del usuario
    ---
    tags:
      - Favoritos
    security:
      - Bearer: []
    responses:
      200:
        description: Lista de favoritos obtenida exitosamente
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Lista de favoritos obtenida"
            total:
              type: integer
              example: 5
            favoritos:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  titulo:
                    type: string
                  fecha:
                    type: string
                    format: date
                  url_imagen:
                    type: string
                  explicacion:
                    type: string
                  fecha_guardado:
                    type: string
                    format: date-time
      401:
        description: Token inválido
      500:
        description: Error interno
    """
    try:
        user_id = int(get_jwt_identity())
        
        favoritos = Favorito.query.filter_by(user_id=user_id).all()
        
        return jsonify({
            'mensaje': 'Lista de favoritos obtenida',
            'total': len(favoritos),
            'favoritos': [fav.to_dict() for fav in favoritos]
        }), 200
        
    except Exception as e:
        return jsonify({'mensaje': f'Error en el servidor: {str(e)}'}), 500

@nasa_bp.route('/favoritos/<int:favorito_id>', methods=['DELETE'])
@jwt_required()
def eliminar_favorito(favorito_id):
    """
    Eliminar un favorito
    ---
    tags:
      - Favoritos
    security:
      - Bearer: []
    parameters:
      - in: path
        name: favorito_id
        type: integer
        required: true
        example: 1
        description: ID del favorito a eliminar
    responses:
      200:
        description: Favorito eliminado exitosamente
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Favorito eliminado exitosamente"
      401:
        description: Token inválido
      404:
        description: Favorito no encontrado
      500:
        description: Error interno
    """
    try:
        user_id = int(get_jwt_identity())
        
        favorito = Favorito.query.filter_by(id=favorito_id, user_id=user_id).first()
        
        if not favorito:
            return jsonify({'mensaje': 'Favorito no encontrado'}), 404
        
        db.session.delete(favorito)
        db.session.commit()
        
        return jsonify({'mensaje': 'Favorito eliminado exitosamente'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'mensaje': f'Error en el servidor: {str(e)}'}), 500

@nasa_bp.route('/historial', methods=['GET'])
@jwt_required()
def obtener_historial():
    """
    Obtener historial de búsquedas del usuario
    ---
    tags:
      - Historial
    security:
      - Bearer: []
    parameters:
      - in: query
        name: limit
        type: integer
        required: false
        default: 20
        example: 10
        description: Número máximo de registros a devolver
    responses:
      200:
        description: Historial de búsquedas obtenido exitosamente
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Historial de búsquedas obtenido"
            total:
              type: integer
              example: 3
            historial:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  fecha_consulta:
                    type: string
                    format: date-time
                  fecha_imagen:
                    type: string
                    format: date
                  titulo:
                    type: string
                  url_imagen:
                    type: string
      401:
        description: Token inválido
      500:
        description: Error interno
    """
    try:
        user_id = int(get_jwt_identity())
        
        # Obtener parámetro de límite
        limite = request.args.get('limit', 20, type=int)
        
        historial = Historial.query.filter_by(user_id=user_id).order_by(
            Historial.fecha_consulta.desc()
        ).limit(limite).all()
        
        return jsonify({
            'mensaje': 'Historial de búsquedas obtenido',
            'total': len(historial),
            'historial': [h.to_dict() for h in historial]
        }), 200
        
    except Exception as e:
        return jsonify({'mensaje': f'Error en el servidor: {str(e)}'}), 500

@nasa_bp.route('/historial', methods=['DELETE'])
@jwt_required()
def limpiar_historial():
    """
    Limpiar historial de búsquedas del usuario
    ---
    tags:
      - Historial
    security:
      - Bearer: []
    responses:
      200:
        description: Historial eliminado exitosamente
        schema:
          type: object
          properties:
            mensaje:
              type: string
              example: "Historial eliminado exitosamente"
      401:
        description: Token inválido
      500:
        description: Error interno
    """
    try:
        user_id = int(get_jwt_identity())
        
        Historial.query.filter_by(user_id=user_id).delete()
        db.session.commit()
        
        return jsonify({'mensaje': 'Historial eliminado exitosamente'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'mensaje': f'Error en el servidor: {str(e)}'}), 500
