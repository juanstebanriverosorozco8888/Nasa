# NASA APOD API - Documentación Completa 🚀

API REST que permite consultar imágenes astronómicas del día desde la API de NASA y gestionar favoritos e historial de búsquedas con autenticación JWT.

---

## 📋 Tabla de Contenidos
- [Descripción General](#descripción-general)
- [Arquitectura](#arquitectura)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Uso de la API](#uso-de-la-api)
- [Base de Datos](#base-de-datos)
- [Endpoints Disponibles](#endpoints-disponibles)
- [Autenticación](#autenticación)
- [Estructura de Archivos](#estructura-de-archivos)

---

## 🎯 Descripción General

Esta es una API REST desarrollada con **Flask** que permite:
- ✅ **Registrarse e iniciar sesión** con autenticación JWT
- ✅ **Consultar imágenes astronómicas** del día desde NASA APOD
- ✅ **Guardar favoritos** de imágenes
- ✅ **Ver historial** de búsquedas
- ✅ **Documentación interactiva** con Swagger/OpenAPI

### Características Principales
- 🔐 Autenticación con JWT (JSON Web Tokens)
- 🗄️ Base de datos SQLAlchemy (SQLite/MySQL)
- 📚 Documentación automática con Flasgger
- 🔗 CORS habilitado para consumo desde frontend
- 🛡️ Contraseñas encriptadas con bcrypt
- 📱 Respuestas en JSON bien estructuradas

---

## 🏗️ Arquitectura

La aplicación sigue el patrón **MVC (Model-View-Controller)** con **Blueprint** para modularidad:

```
NASA APOD API
├── models.py          (Modelos de BD)
├── auth.py            (Blueprints de autenticación)
├── nasa.py            (Blueprints de endpoints de NASA)
├── config.py          (Configuración por ambiente)
├── app.py             (Fábrica de aplicación)
├── init_db.py         (Inicialización de BD)
└── requirements.txt   (Dependencias)
```

### Flujo General

```
Usuario
  ↓
Frontend (Swagger o Cliente)
  ↓
Endpoints Públicos (/auth/register, /auth/login)
  ↓
JWT Token obtenido
  ↓
Endpoints Protegidos (/api/apod, /api/favoritos, /api/historial)
  ↓
Base de Datos (SQLAlchemy)
```

---

## 🔧 Instalación

### 1. Clonar o descargar el proyecto
```bash
cd c:\Users\SENA\Documents\Flask
```

### 2. Crear y activar entorno virtual
```bash
# Crear
python -m venv .venv

# Activar (Windows)
.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
Crear archivo `.env` en la raíz del proyecto:

```env
# Configuración Flask
FLASK_ENV=development
SECRET_KEY=tu_clave_secreta_aqui
JWT_SECRET_KEY=tu_clave_jwt_aqui

# Base de Datos (opcional, por defecto SQLite)
DATABASE_URL=sqlite:///nasa_api.db

# NASA API Key (obtener en https://api.nasa.gov/)
NASA_API_KEY=tu_api_key_de_nasa_aqui
```

### 5. Inicializar la base de datos
```bash
python init_db.py
```

### 6. Ejecutar la aplicación
```bash
python app.py
```

La aplicación estará disponible en: `http://localhost:5000`

---

## ⚙️ Configuración

### Variables de Entorno

| Variable | Descripción | Valor por Defecto |
|----------|------------|------------------|
| `FLASK_ENV` | Ambiente (development, production) | development |
| `SECRET_KEY` | Clave secreta Flask | dev-secret-key |
| `JWT_SECRET_KEY` | Clave secreta JWT | jwt-secret-key |
| `DATABASE_URL` | URL de la BD | sqlite:///nasa_api.db |
| `NASA_API_KEY` | API Key de NASA | (requerida) |

### Obtener API Key de NASA
1. Ir a: https://api.nasa.gov/
2. Completar el formulario
3. Recibirás tu API Key por email
4. Guardarla en `.env` como `NASA_API_KEY`

### Configuración por Ambiente

**Development** (config.py - DevelopmentConfig)
- Debug activado
- Base de datos: SQLite local
- Ideal para desarrollo

**Production** (config.py - ProductionConfig)
- Debug desactivado
- Base de datos: MySQL recomendado
- Más seguro y rápido

---

## 🌐 Uso de la API

### Acceso a Swagger (Documentación Interactiva)

📍 **URL:** `http://localhost:5000/apidocs/`

En Swagger puedes:
- Ver todos los endpoints disponibles
- Probar cada endpoint directamente
- Autorizar con JWT
- Ver ejemplos de respuesta

### Flujo Típico de Uso

#### 1. **Registrarse (Público - Sin autenticación)**
```bash
POST /auth/register
Content-Type: application/json

{
  "username": "mi_usuario",
  "email": "usuario@example.com",
  "password": "contraseña_segura"
}
```

**Respuesta (201):**
```json
{
  "mensaje": "Usuario registrado exitosamente",
  "usuario": {
    "id": 1,
    "username": "mi_usuario",
    "email": "usuario@example.com",
    "fecha_registro": "2026-04-08T10:30:00"
  }
}
```

#### 2. **Iniciar Sesión (Público - Sin autenticación)**
```bash
POST /auth/login
Content-Type: application/json

{
  "username": "mi_usuario",
  "password": "contraseña_segura"
}
```

**Respuesta (200):**
```json
{
  "mensaje": "Inicio de sesión exitoso",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": "1 hour",
  "usuario": {
    "id": 1,
    "username": "mi_usuario",
    "email": "usuario@example.com",
    "fecha_registro": "2026-04-08T10:30:00"
  },
  "instrucciones": {
    "paso_1": "Copia el valor completo de 'access_token'",
    "paso_2": "Click en el botón 'Authorize' (arriba a la derecha en Swagger)",
    "paso_3": "Pega: Bearer [tu_token]",
    "paso_4": "Ya puedes usar todos los endpoints protegidos"
  }
}
```

#### 3. **Usar Token en Swagger**
1. Click en el botón **"Authorize"** (candado) en la esquina superior derecha
2. Pega: `Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
3. Click en "Authorize"
4. Ya puedes probar endpoints protegidos

#### 4. **Obtener Imagen del Día (Protegido - Requiere JWT)**
```bash
GET /api/apod
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Con fecha específica:
GET /api/apod?date=2026-03-04
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Respuesta (200):**
```json
{
  "mensaje": "Imagen del día obtenida exitosamente",
  "datos": {
    "titulo": "Spiral Galaxy NGC 1232",
    "fecha": "2026-03-04",
    "url_imagen": "https://apod.nasa.gov/apod/image/...",
    "url_hd": "https://apod.nasa.gov/apod/image/..._hd.jpg",
    "explicacion": "Una hermosa galaxia espiral vista desde el espacio...",
    "copyright": "© NASA",
    "media_type": "image"
  }
}
```

#### 5. **Guardar como Favorito (Protegido)**
```bash
POST /api/favoritos
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "titulo": "Spiral Galaxy NGC 1232",
  "fecha": "2026-03-04",
  "url_imagen": "https://apod.nasa.gov/apod/image/...",
  "explicacion": "Una hermosa galaxia espiral"
}
```

**Respuesta (201):**
```json
{
  "mensaje": "Favorito guardado exitosamente",
  "favorito": {
    "id": 1,
    "titulo": "Spiral Galaxy NGC 1232",
    "fecha": "2026-03-04",
    "url_imagen": "https://apod.nasa.gov/apod/image/...",
    "explicacion": "Una hermosa galaxia espiral",
    "fecha_guardado": "2026-04-08T10:35:00"
  }
}
```

#### 6. **Ver Favoritos (Protegido)**
```bash
GET /api/favoritos
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Respuesta (200):**
```json
{
  "mensaje": "Favoritos obtenidos exitosamente",
  "total": 1,
  "favoritos": [
    {
      "id": 1,
      "titulo": "Spiral Galaxy NGC 1232",
      "fecha": "2026-03-04",
      "url_imagen": "https://apod.nasa.gov/apod/image/...",
      "explicacion": "Una hermosa galaxia espiral",
      "fecha_guardado": "2026-04-08T10:35:00"
    }
  ]
}
```

#### 7. **Ver Historial (Protegido)**
```bash
GET /api/historial
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Ver últimas 10 búsquedas:
GET /api/historial?limit=10
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 🗄️ Base de Datos

### Estructura de Tablas

#### Tabla: `usuarios`
```sql
CREATE TABLE usuarios (
  id INTEGER PRIMARY KEY,
  username VARCHAR(80) UNIQUE NOT NULL,
  email VARCHAR(120) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL,
  fecha_registro DATETIME DEFAULT datetime('now')
)
```

**Campos:**
- `id`: Identificador único
- `username`: Nombre de usuario único
- `email`: Email único y validado
- `password`: Contraseña encriptada con bcrypt
- `fecha_registro`: Fecha de creación

#### Tabla: `favoritos`
```sql
CREATE TABLE favoritos (
  id INTEGER PRIMARY KEY,
  titulo VARCHAR(255) NOT NULL,
  fecha VARCHAR(10) NOT NULL,
  url_imagen TEXT NOT NULL,
  explicacion TEXT,
  fecha_guardado DATETIME DEFAULT datetime('now'),
  user_id INTEGER FOREIGN KEY REFERENCES usuarios(id)
)
```

**Campos:**
- `id`: Identificador único
- `titulo`: Título de la imagen
- `fecha`: Fecha de la imagen APOD (YYYY-MM-DD)
- `url_imagen`: URL de la imagen
- `explicacion`: Descripción de la imagen
- `fecha_guardado`: Cuándo se guardó
- `user_id`: Relación con usuario

#### Tabla: `historial`
```sql
CREATE TABLE historial (
  id INTEGER PRIMARY KEY,
  fecha_consulta DATETIME DEFAULT datetime('now'),
  fecha_imagen VARCHAR(10) NOT NULL,
  titulo VARCHAR(255),
  url_imagen TEXT,
  user_id INTEGER FOREIGN KEY REFERENCES usuarios(id)
)
```

**Campos:**
- `id`: Identificador único
- `fecha_consulta`: Cuándo se consultó
- `fecha_imagen`: Fecha de la imagen APOD
- `titulo`: Título de la imagen
- `url_imagen`: URL de la imagen
- `user_id`: Relación con usuario

### Relaciones

```
Usuario (1) ─── (N) Favorito
Usuario (1) ─── (N) Historial
```

- Un usuario puede tener múltiples favoritos
- Un usuario puede tener múltiple historial
- Al eliminar un usuario, se eliminan sus favoritos e historial (CASCADE)

---

## 📡 Endpoints Disponibles

### 🔓 **Públicos (Sin autenticación)**

| Método | Endpoint | Descripción |
|--------|----------|------------|
| GET | `/` | Mensaje de bienvenida con info de la API |
| GET | `/login` | Instrucciones para iniciar sesión |
| POST | `/auth/register` | Registrar nuevo usuario |
| POST | `/auth/login` | Iniciar sesión y obtener JWT |
| GET | `/auth/demo-token` | Obtener token de demostración |

### 🔐 **Protegidos (Requieren JWT)**

| Método | Endpoint | Descripción |
|--------|----------|------------|
| GET | `/api/apod` | Obtener imagen del día |
| GET | `/api/apod?date=YYYY-MM-DD` | Obtener imagen de fecha específica |
| POST | `/api/favoritos` | Guardar una imagen como favorita |
| GET | `/api/favoritos` | Listar todos los favoritos del usuario |
| DELETE | `/api/favoritos/<id>` | Eliminar un favorito |
| GET | `/api/historial` | Ver historial de búsquedas |
| GET | `/api/historial?limit=10` | Ver últimas N búsquedas |
| DELETE | `/api/historial` | Limpiar todo el historial |

### 📚 **Documentación**

| Método | Endpoint | Descripción |
|--------|----------|------------|
| GET | `/apidocs/` | Interfaz Swagger UI |
| GET | `/apidocs.json` | Especificación OpenAPI en JSON |

---

## 🔐 Autenticación

### ¿Cómo funciona JWT?

1. **Usuario se registra o inicia sesión** → GET de token
2. **Token es un JWT** (JSON Web Token) firmado
3. **Incluir en cada solicitud** en el header `Authorization`
4. **Servidor verifica** la firma del token
5. **Token expira** en 1 hora

### Formato del Header de Autorización

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MSwiZXhwIjoxNjQ5MzcyNDAwfQ.signature
```

**Estructura JWT:**
```
[Header].[Payload].[Signature]

Header: {"alg":"HS256","typ":"JWT"}
Payload: {"id":1,"exp":1649372400}
Signature: (Firmado con JWT_SECRET_KEY)
```

### Códigos de Error de Autenticación

| Código | Significado | Solución |
|--------|------------|---------|
| 400 | Faltan usuario o contraseña | Verifica el formato JSON |
| 401 | Credenciales inválidas | Usuario/contraseña incorrecto |
| 401 | Token expirado | Obtén un nuevo token |
| 401 | Token inválido | Verifica el formato `Bearer [token]` |
| 409 | Usuario ya existe | Usa otro nombre de usuario |

---

## 📁 Estructura de Archivos

### `app.py`
**Fábrica de la aplicación Flask**
- Crea instancia de Flask
- Inicializa extensiones (DB, JWT, CORS, Swagger)
- Registra blueprints
- Define rutas principales
- Maneja errores globales

**Funciones principales:**
```python
create_app(config_name='development')  # Fábrica de app
```

### `models.py`
**Modelos de la Base de Datos con SQLAlchemy**

**Clases:**
- `Usuario`: Tabla de usuarios con contraseña encriptada
- `Favorito`: Tabla de imágenes guardadas como favoritas
- `Historial`: Tabla de búsquedas realizadas

**Métodos:**
- `Usuario.establecer_password()`: Encripta contraseña
- `Usuario.verificar_password()`: Valida contraseña
- `.to_dict()`: Convierte a JSON

### `auth.py`
**Blueprint de autenticación**

**Endpoints:**
- `POST /auth/register`: Registrar usuario
- `POST /auth/login`: Obtener JWT
- `GET /auth/demo-token`: Token de demostración

**Funcionalidad:**
- Validación de datos
- Verificación de duplicados
- Encriptación de contraseña
- Generación de JWT

### `nasa.py`
**Blueprint de endpoints de NASA APOD**

**Endpoints:**
- `GET /api/apod`: Obtener imagen APOD
- `POST /api/favoritos`: Guardar favorito
- `GET /api/favoritos`: Listar favoritos
- `DELETE /api/favoritos/<id>`: Eliminar favorito
- `GET /api/historial`: Ver historial
- `DELETE /api/historial`: Limpiar historial

**Funcionalidad:**
- Consulta a API de NASA
- Manejo de errores de conexión
- Registro en historial automático
- Gestión de favoritos

### `config.py`
**Configuración por ambiente**

**Clases:**
- `Config`: Configuración base
- `DevelopmentConfig`: Para desarrollo
- `ProductionConfig`: Para producción
- `TestingConfig`: Para pruebas

**Variables:**
```python
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
```

### `init_db.py`
**Inicialización de la base de datos**

**Uso:**
```bash
python init_db.py  # Crea las tablas
```

### `requirements.txt`
**Dependencias del proyecto**

```
Flask==2.3.3                    # Framework web
Flask-SQLAlchemy==3.0.5         # ORM para BD
Flask-JWT-Extended==4.4.4       # Autenticación JWT
Flask-CORS==4.0.0               # CORS
Flasgger==0.9.7.1               # Swagger/OpenAPI
requests==2.31.0                # HTTP requests
python-dotenv==1.0.0            # Variables de entorno
bcrypt==4.0.1                   # Encriptación
PyMySQL==1.1.0                  # Driver MySQL (opcional)
cryptography==41.0.3            # Criptografía
```

---

## 🚀 Ejemplos de Uso con cURL

### Registrarse
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "mi_usuario",
    "email": "usuario@example.com",
    "password": "contraseña_segura"
  }'
```

### Iniciar Sesión
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "mi_usuario",
    "password": "contraseña_segura"
  }'
```

### Obtener Imagen del Día
```bash
curl -X GET http://localhost:5000/api/apod \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### Guardar Favorito
```bash
curl -X POST http://localhost:5000/api/favoritos \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -H "Content-Type: application/json" \
  -d '{
    "titulo": "Spiral Galaxy",
    "fecha": "2026-03-04",
    "url_imagen": "https://...",
    "explicacion": "Una hermosa galaxia"
  }'
```

---

## 🐛 Solución de Problemas

### Error: "NASA_API_KEY no configurada"
**Solución:** Crear archivo `.env` con `NASA_API_KEY=tu_clave_aqui`

### Error: "Connection to NASA API failed"
**Solución:** Verificar que tengas conexión a internet

### Error: "Token expirado"
**Solución:** Obtén un nuevo token iniciando sesión de nuevo

### Error: "Database locked"
**Solución:** Reinicia la aplicación

### Error 500 en registrarse
**Solución:** Verifica que el usuario/email no exista ya

---

## 📊 Estadísticas de la Aplicación

- **Endpoints totales:** 13+
- **Tablas en BD:** 3
- **Dependencias:** 10
- **Documentación:** Swagger UI integrada
- **Autenticación:** JWT (1 hora de expiración)

---

## 🔄 Mejoras Futuras

- [ ] Refresh tokens
- [ ] Roles y permisos
- [ ] Rate limiting
- [ ] API key para acceso programático
- [ ] Búsqueda avanzada de favoritos
- [ ] Exportar datos
- [ ] Notificaciones push

---

## 📧 Contacto y Soporte

Para preguntas o problemas:
- Email: info@nasaapod.local
- Requiere: NASA API Key (obtener en https://api.nasa.gov/)

---

**Versión:** 1.0.0  
**Última actualización:** 2026-04-08  
**Estado:** ✅ En producción  
