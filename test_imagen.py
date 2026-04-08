#!/usr/bin/env python
"""
Script para probar obtener imagen de NASA APOD con tu API
"""
import requests
import json
import sys

BASE_URL = "http://localhost:5000"

print("=" * 70)
print("TEST COMPLETO DE LA API")
print("=" * 70)

try:
    # PASO 0: Debug headers
    print("\n[DEBUG] Probando que el servidor responda...")
    debug_response = requests.get(f"{BASE_URL}/debug-headers")
    print(f"    Status: {debug_response.status_code}")
    print(f"    OK - Servidor respondiendo")
    
    # PASO 1: Obtener token
    print("\n[1] Obteniendo token...")
    token_response = requests.get(f"{BASE_URL}/auth/demo-token")
    
    if token_response.status_code != 200:
        print(f"    ERROR ({token_response.status_code}): {token_response.json()}")
        sys.exit(1)
    
    token_data = token_response.json()
    token = token_data['access_token']
    print(f"    Token obtenido: {token[:50]}...")
    
    # PASO 2: Debug - Decodificar token
    print("\n[DEBUG] Decodificando token...")
    headers = {'Authorization': f'Bearer {token}'}
    debug_token_response = requests.post(
        f"{BASE_URL}/debug-token-test",
        headers=headers
    )
    
     
    print(f"    Status: {debug_token_response.status_code}")
    result = debug_token_response.json()
    
    if debug_token_response.status_code == 200:
        print(f"    Usuario ID: {result['user_id']}")
        print(f"    Token decodificado correctamente")
    else:
        print(f"    ERROR: {result}")
    
    # PASO 3: Probar endpoint sin fecha
    print("\n[3] Probando GET /api/apod (SIN FECHA)...")
    print(f"    Headers: {headers}")
    
    apod_response = requests.get(
        f"{BASE_URL}/api/apod",
        headers=headers
    )
    
    print(f"    Status: {apod_response.status_code}")
    result = apod_response.json()
    
    if apod_response.status_code == 200:
        data = result['datos']
        print(f"    Titulo: {data['titulo']}")
        print(f"    Fecha: {data['fecha']}")
        print(f"    URL: {data['url_imagen'][:60]}...")
        print("    EXITO!")
    else:
        print(f"    ERROR: {result}")
    
    # PASO 4: Probar endpoint con fecha
    print("\n[4] Probando GET /api/apod (CON FECHA: 2026-03-01)...")
    
    apod_response = requests.get(
        f"{BASE_URL}/api/apod?date=2026-03-01",
        headers=headers
    )
    
    print(f"    Status: {apod_response.status_code}")
    
    if apod_response.status_code == 200:
        result = apod_response.json()
        data = result['datos']
        print(f"    Titulo: {data['titulo']}")
        print(f"    Fecha: {data['fecha']}")
        print(f"    URL: {data['url_imagen'][:60]}...")
        print("    EXITO!")
    else:
        print(f"    ERROR: {apod_response.json()}")
    
    print("\n" + "=" * 70)
    print("TESTE COMPLETADO")
    print("=" * 70)

except requests.exceptions.ConnectionError:
    print("\nERROR: No se puede conectar al servidor")
    print("Asegúrate de que Flask está ejecutándose: python app.py")
    sys.exit(1)
except Exception as e:
    print(f"\nERROR inesperado: {type(e).__name__}: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

