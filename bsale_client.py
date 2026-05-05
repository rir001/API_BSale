import os
import requests
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env
load_dotenv()

BSALE_TOKEN = os.getenv('BSALE_ACCESS_TOKEN')
BASE_URL = 'https://api.bsale.cl/v1'

def get_headers():
    """Retorna los headers necesarios para la autenticación en Bsale"""
    return {
        'access_token': BSALE_TOKEN,
        'Accept': 'application/json'
    }

def inspect_and_save_structure():
    """
    Consulta los endpoints principales de Bsale y guarda sus parámetros en un archivo Markdown.
    """
    if not BSALE_TOKEN or BSALE_TOKEN == 'tu_token_aqui':
        print("Error: Por favor configura tu token de Bsale en el archivo .env")
        return

    endpoints = [
        'products', 'variants', 'stocks', 'clients', 
        'documents', 'document_types', 'offices', 'payment_types', 'price_lists'
    ]
    
    filename = "estructura_bsale.md"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("# Estructura Base de Datos Bsale (API)\n\n")
        f.write("Este archivo documenta los parámetros devueltos por los principales endpoints de la API de Bsale.\n\n")
        
        for endpoint in endpoints:
            url = f"{BASE_URL}/{endpoint}.json"
            print(f"Consultando la estructura de '{endpoint}'...")
            
            try:
                response = requests.get(url, headers=get_headers())
                response.raise_for_status()
                data = response.json()
                
                items = data.get('items', [])
                
                f.write(f"## Endpoint: `{endpoint}`\n\n")
                
                if items:
                    first_item = items[0]
                    f.write("| Campo (Parámetro) | Tipo de Dato | Ejemplo de Valor |\n")
                    f.write("|-------------------|--------------|------------------|\n")
                    for key, value in first_item.items():
                        # Limpiar el ejemplo para que no rompa la tabla de markdown
                        ejemplo = str(value).replace('\n', ' ').replace('|', '')
                        # Si el string es muy largo (ej. una url o diccionario grande), lo trucamos
                        if len(ejemplo) > 60:
                            ejemplo = ejemplo[:57] + "..."
                        tipo = type(value).__name__
                        f.write(f"| `{key}` | `{tipo}` | {ejemplo} |\n")
                    f.write("\n")
                else:
                    f.write("*No hay datos actualmente en este endpoint para analizar la estructura.*\n\n")
                    
            except requests.exceptions.RequestException as e:
                print(f"Error consultando {endpoint}: {e}")
                f.write(f"**Error consultando esta tabla**: `{e}`\n\n")
                
    print(f"\n¡Listo! Se ha generado el archivo {filename} con toda la estructura.")

def test_connection():
    """
    Prueba la conexión a la API de Bsale obteniendo la lista de variantes (productos).
    """
    if not BSALE_TOKEN or BSALE_TOKEN == 'tu_token_aqui':
        print("Error: Por favor configura tu token de Bsale en el archivo .env")
        return

    url = f"{BASE_URL}/variants.json"
    try:
        print("Intentando conectar a la API de Bsale...")
        response = requests.get(url, headers=get_headers())
        response.raise_for_status()
        data = response.json()
        print("¡Conexión exitosa!")
        print(f"Se obtuvieron {len(data.get('items', []))} registros en la primera página.")
    except requests.exceptions.RequestException as e:
        print(f"Error de conexión: {e}")

if __name__ == "__main__":
    # test_connection()
    inspect_and_save_structure()
