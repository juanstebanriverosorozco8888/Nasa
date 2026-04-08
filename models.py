from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from bcrypt import hashpw, gensalt, checkpw

db = SQLAlchemy()

class Usuario(db.Model):
    """Modelo para la tabla de usuarios"""
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    favoritos = db.relationship('Favorito', backref='usuario', lazy=True, cascade='all, delete-orphan')
    historial = db.relationship('Historial', backref='usuario', lazy=True, cascade='all, delete-orphan')
    
    def establecer_password(self, password):
        """Encripta y guarda la contraseña"""
        self.password = hashpw(password.encode('utf-8'), gensalt()).decode('utf-8')
    
    def verificar_password(self, password):
        """Verifica si la contraseña es correcta"""
        return checkpw(password.encode('utf-8'), self.password.encode('utf-8'))
    
    def to_dict(self):
        """Convierte el usuario a diccionario"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'fecha_registro': self.fecha_registro.isoformat()
        }

class Favorito(db.Model):
    """Modelo para la tabla de favoritos"""
    __tablename__ = 'favoritos'
    
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(255), nullable=False)
    fecha = db.Column(db.String(10), nullable=False)
    url_imagen = db.Column(db.Text, nullable=False)
    explicacion = db.Column(db.Text)
    fecha_guardado = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    
    def to_dict(self):
        """Convierte el favorito a diccionario"""
        return {
            'id': self.id,
            'titulo': self.titulo,
            'fecha': self.fecha,
            'url_imagen': self.url_imagen,
            'explicacion': self.explicacion,
            'fecha_guardado': self.fecha_guardado.isoformat()
        }

class Historial(db.Model):
    """Modelo para la tabla de historial de búsquedas"""
    __tablename__ = 'historial'
    
    id = db.Column(db.Integer, primary_key=True)
    fecha_consulta = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_imagen = db.Column(db.String(10), nullable=False)
    titulo = db.Column(db.String(255))
    url_imagen = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    
    def to_dict(self):
        """Convierte el historial a diccionario"""
        return {
            'id': self.id,
            'fecha_consulta': self.fecha_consulta.isoformat(),
            'fecha_imagen': self.fecha_imagen,
            'titulo': self.titulo,
            'url_imagen': self.url_imagen
        }
