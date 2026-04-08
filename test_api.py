#!/usr/bin/env python
"""
Script para probar la API de NASA APOD
Puedes ejecutarlo con: python test_api.py
"""

import requests
import json
from datetime import datetime
import random
import string

# Configuración
BASE_URL = "http://localhost:5000"

# Generar nombres únicos para evitar conflictos
def generar_username():
    """Generar un nombre de usuario único"""
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"aprendiz_{random_str}"

USERNAME = generar_username()
PASSWORD = "test_password_123"
EMAIL = f"{USERNAME}@example.com"

# Color codes para output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_section(title):
    """Imprimir sección con formato"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}{Colors.ENDC}\n")

def print_success(message):
    """Imprimir mensaje de éxito"""
    print(f"{Colors.OKGREEN}✓ {message}{Colors.ENDC}")

def print_error(message):
    """Imprimir mensaje de error"""
    print(f"{Colors.FAIL}✗ {message}{Colors.ENDC}")

def print_info(message):
    """Imprimir mensaje de información"""
    print(f"{Colors.OKCYAN}ℹ {message}{Colors.ENDC}")

def print_json(data):
    """Imprimir JSON formateado"""
    print(json.dumps(data, indent=2, ensure_ascii=False))

# Variables globales
access_token = None
usuario_id = None
favorito_id = None

def test_registro():
    """Prueba: Registrar un nuevo usuario"""
    global access_token, usuario_id
    
    print_section("1️⃣  PRUEBA: Registrar Usuario")
    
    url = f"{BASE_URL}/auth/register"
    payload = {
        "username": USERNAME,
        "email": EMAIL,
        "password": PASSWORD
    }
    
    print_info(f"POST {url}")
    print("Payload:")
    print_json(payload)
    
    try:
        response = requests.post(url, json=payload)
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 201:
            print_success("Usuario registrado exitosamente")
            data = response.json()
            print_json(data)
            usuario_id = data.get('usuario', {}).get('id')
            return True
        else:
            print_error(f"Error: {response.status_code}")
            print_json(response.json())
            return False
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        return False

def test_login():
    """Prueba: Iniciar sesión"""
    global access_token
    
    print_section("2️⃣  PRUEBA: Iniciar Sesión")
    
    url = f"{BASE_URL}/auth/login"
    payload = {
        "username": USERNAME,
        "password": PASSWORD
    }
    
    print_info(f"POST {url}")
    print("Payload:")
    print_json(payload)
    
    try:
        response = requests.post(url, json=payload)
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 200:
            print_success("Inicio de sesión exitoso")
            data = response.json()
            access_token = data.get('access_token')
            print_json(data)
            
            if access_token:
                print_success(f"Token obtenido: {access_token[:50]}...")
                return True
            else:
                print_error("No se obtuvo token")
                return False
        else:
            print_error(f"Error: {response.status_code}")
            print_json(response.json())
            return False
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        return False

def test_obtener_apod():
    """Prueba: Obtener imagen del día"""
    global favorito_id
    
    print_section("3️⃣  PRUEBA: Obtener Imagen Astronómica del Día (APOD)")
    
    if not access_token:
        print_error("No hay token disponible. Es necesario iniciar sesión primero.")
        return False
    
    url = f"{BASE_URL}/api/apod"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    print_info(f"GET {url}")
    print(f"Headers: Authorization: Bearer <token>")
    
    try:
        response = requests.get(url, headers=headers)
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 200:
            print_success("Imagen obtenida exitosamente")
            data = response.json()
            datos_imagen = data.get('datos', {})
            
            # Mostrar información relevante
            print(f"\nTítulo: {datos_imagen.get('titulo')}")
            print(f"Fecha: {datos_imagen.get('fecha')}")
            print(f"Tipo: {datos_imagen.get('media_type')}")
            print(f"URL: {datos_imagen.get('url_imagen')}")
            print(f"Explicación: {datos_imagen.get('explicacion')[:100]}...")
            
            # Guardar para probar favoritos
            global ultima_imagen
            ultima_imagen = datos_imagen
            
            return True
        else:
            print_error(f"Error: {response.status_code}")
            print_json(response.json())
            return False
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        return False

ultima_imagen = {}

def test_guardar_favorito():
    """Prueba: Guardar imagen como favorita"""
    global access_token, favorito_id, ultima_imagen
    
    print_section("4️⃣  PRUEBA: Guardar Imagen como Favorito")
    
    if not access_token:
        print_error("No hay token disponible.")
        return False
    
    if not ultima_imagen:
        print_error("No hay imagen disponible. Ejecuta primero la prueba de APOD.")
        return False
    
    url = f"{BASE_URL}/api/favoritos"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "titulo": ultima_imagen.get('titulo'),
        "fecha": ultima_imagen.get('fecha'),
        "url_imagen": ultima_imagen.get('url_imagen'),
        "explicacion": ultima_imagen.get('explicacion')
    }
    
    print_info(f"POST {url}")
    print("Payload:")
    print_json(payload)
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 201:
            print_success("Favorito guardado exitosamente")
            data = response.json()
            print_json(data)
            favorito_id = data.get('favorito', {}).get('id')
            return True
        else:
            print_error(f"Error: {response.status_code}")
            print_json(response.json())
            return False
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        return False

def test_listar_favoritos():
    """Prueba: Listar favoritos"""
    
    print_section("5️⃣  PRUEBA: Listar Favoritos")
    
    if not access_token:
        print_error("No hay token disponible.")
        return False
    
    url = f"{BASE_URL}/api/favoritos"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    print_info(f"GET {url}")
    print(f"Headers: Authorization: Bearer <token>")
    
    try:
        response = requests.get(url, headers=headers)
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 200:
            print_success("Lista de favoritos obtenida")
            data = response.json()
            
            total = data.get('total', 0)
            print(f"Total de favoritos: {total}")
            
            if total > 0:
                for i, fav in enumerate(data.get('favoritos', []), 1):
                    print(f"\n  {i}. {fav.get('titulo')}")
                    print(f"     Fecha: {fav.get('fecha')}")
                    print(f"     Guardado: {fav.get('fecha_guardado')}")
            
            return True
        else:
            print_error(f"Error: {response.status_code}")
            print_json(response.json())
            return False
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        return False

def test_eliminar_favorito():
    """Prueba: Eliminar un favorito"""
    
    print_section("6️⃣  PRUEBA: Eliminar Favorito")
    
    if not access_token or not favorito_id:
        print_error("No hay token o ID de favorito disponible.")
        return False
    
    url = f"{BASE_URL}/api/favoritos/{favorito_id}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    print_info(f"DELETE {url}")
    
    try:
        response = requests.delete(url, headers=headers)
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 200:
            print_success("Favorito eliminado exitosamente")
            data = response.json()
            print_json(data)
            return True
        else:
            print_error(f"Error: {response.status_code}")
            print_json(response.json())
            return False
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        return False

def test_obtener_historial():
    """Prueba: Obtener historial de búsquedas"""
    
    print_section("7️⃣  PRUEBA: Obtener Historial de Búsquedas")
    
    if not access_token:
        print_error("No hay token disponible.")
        return False
    
    url = f"{BASE_URL}/api/historial"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    print_info(f"GET {url}")
    print(f"Headers: Authorization: Bearer <token>")
    
    try:
        response = requests.get(url, headers=headers)
        print(f"\nStatus: {response.status_code}")
        
        if response.status_code == 200:
            print_success("Historial obtenido")
            data = response.json()
            
            total = data.get('total', 0)
            print(f"Total de búsquedas: {total}")
            
            if total > 0:
                for i, historial in enumerate(data.get('historial', []), 1):
                    print(f"\n  {i}. {historial.get('titulo')}")
                    print(f"     Fecha imagen: {historial.get('fecha_imagen')}")
                    print(f"     Consultado: {historial.get('fecha_consulta')}")
            
            return True
        else:
            print_error(f"Error: {response.status_code}")
            print_json(response.json())
            return False
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        return False

def main():
    """Función principal para ejecutar todas las pruebas"""
    
    print(f"\n{Colors.BOLD}{Colors.OKBLUE}")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  🚀 PRUEBAS DE LA API DE NASA APOD CON FLASK               ║")
    print("║  Iniciadas: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "    ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print(f"{Colors.ENDC}\n")
    
    # Flujo de pruebas
    resultados = {
        "Registrar Usuario": test_registro(),
        "Iniciar Sesión": test_login(),
        "Obtener APOD": test_obtener_apod(),
        "Guardar Favorito": test_guardar_favorito(),
        "Listar Favoritos": test_listar_favoritos(),
        "Obtener Historial": test_obtener_historial(),
        "Eliminar Favorito": test_eliminar_favorito(),
    }
    
    # Resumen
    print_section("📊 RESUMEN DE PRUEBAS")
    
    total = len(resultados)
    exitosas = sum(1 for v in resultados.values() if v)
    fallidas = total - exitosas
    
    for nombre, resultado in resultados.items():
        estado = "✓ PASSOU" if resultado else "✗ FALHOU"
        color = Colors.OKGREEN if resultado else Colors.FAIL
        print(f"{color}{estado}{Colors.ENDC} - {nombre}")
    
    print(f"\n{Colors.BOLD}Total: {total} | Exitosas: {Colors.OKGREEN}{exitosas}{Colors.ENDC} | Fallidas: {Colors.FAIL}{fallidas}{Colors.ENDC}{Colors.ENDC}")
    
    if fallidas == 0:
        print(f"\n{Colors.OKGREEN}{Colors.BOLD}🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!{Colors.ENDC}\n")
    else:
        print(f"\n{Colors.WARNING}{Colors.BOLD}⚠️  Algunas pruebas fallaron. Revisa los errores anteriores.{Colors.ENDC}\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.WARNING}Pruebas interrumpidas por el usuario.{Colors.ENDC}\n")
    except Exception as e:
        print(f"\n{Colors.FAIL}Error inesperado: {str(e)}{Colors.ENDC}\n")
