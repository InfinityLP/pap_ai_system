"""
Módulo de estado del sistema.
Contiene la configuración global de la aplicación, el directorio base seguro y la inicialización del sistema de trazabilidad (Logging).
"""

import os
import logging

# Directorio raíz del proyecto absoluto y seguro
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Configuración del Logger de Grado Académico/Producción
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(module)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

SYSTEM_STATE = {
    "mode": "menu",        # menu | image | chat
    "language": "PT",      # Default is Portuguese
    "last_image": None,
    "last_predictions": [],
    "chat_history": [],
    "project_name": "AetherFlora AI"
}
