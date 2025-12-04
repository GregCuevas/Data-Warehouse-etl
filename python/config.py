"""
Módulo de Configuración
=======================
Gestiona la configuración y logging del proyecto
"""

import os
import logging
from datetime import datetime
from typing import Dict
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


def get_db_config() -> Dict[str, str]:
    """
    Obtener configuración de conexión a la base de datos
    
    Returns:
        Dict: Parámetros de conexión
    """
    return {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 5432)),
        'database': os.getenv('DB_NAME', 'datawarehouse_ventas'),
        'user': os.getenv('DB_USER', 'dwuser'),
        'password': os.getenv('DB_PASSWORD', 'dw_secure_2024')
    }


def setup_logging(log_level: str = None) -> logging.Logger:
    """
    Configurar el sistema de logging
    
    Args:
        log_level: Nivel de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        
    Returns:
        Logger: Instancia configurada del logger
    """
    # Obtener nivel de log de ambiente o usar el proporcionado
    if log_level is None:
        log_level = os.getenv('LOG_LEVEL', 'INFO')
    
    # Crear directorio de logs si no existe
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Nombre de archivo de log con timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    log_file = os.path.join(log_dir, f'carga_{timestamp}.log')
    
    # Configurar formato de logging
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Configurar logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        datefmt=date_format,
        handlers=[
            # Handler para archivo
            logging.FileHandler(log_file, encoding='utf-8'),
            # Handler para consola
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"Sistema de logging inicializado")
    logger.info(f"Archivo de log: {log_file}")
    logger.info(f"Nivel de log: {log_level}")
    
    return logger


# Configuración de dimensiones
DIMENSIONES_CONFIG = {
    'dim_tiempo': {
        'nombre': 'Tiempo',
        'descripcion': 'Dimensión temporal con granularidad diaria',
        'registros_esperados': 3652,
        'campos_criticos': ['fecha', 'anio', 'mes', 'dia']
    },
    'dim_cliente': {
        'nombre': 'Cliente',
        'descripcion': 'Información de clientes y segmentación',
        'registros_esperados': 5000,
        'campos_criticos': ['codigo_cliente', 'nombre_completo', 'segmento']
    },
    'dim_producto': {
        'nombre': 'Producto',
        'descripcion': 'Catálogo de productos con jerarquías',
        'registros_esperados': 1200,
        'campos_criticos': ['sku', 'nombre_producto', 'categoria']
    },
    'dim_ubicacion': {
        'nombre': 'Ubicación',
        'descripcion': 'Jerarquía geográfica',
        'registros_esperados': 500,
        'campos_criticos': ['codigo_ubicacion', 'ciudad', 'provincia']
    },
    'dim_vendedor': {
        'nombre': 'Vendedor',
        'descripcion': 'Información del equipo de ventas',
        'registros_esperados': 150,
        'campos_criticos': ['codigo_vendedor', 'nombre_completo', 'nivel']
    }
}


# Configuración de notificaciones (opcional)
EMAIL_CONFIG = {
    'enabled': os.getenv('EMAIL_ENABLED', 'false').lower() == 'true',
    'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
    'smtp_port': int(os.getenv('SMTP_PORT', 587)),
    'sender': os.getenv('EMAIL_SENDER', 'etl@empresa.com'),
    'recipients': os.getenv('EMAIL_RECIPIENTS', 'admin@empresa.com').split(','),
    'password': os.getenv('EMAIL_PASSWORD', '')
}


# Configuración de reportes
REPORT_CONFIG = {
    'output_dir': os.getenv('REPORT_OUTPUT_DIR', '.'),
    'formats': ['csv', 'html'],
    'include_charts': True
}


def get_dimension_config(dimension: str) -> Dict:
    """
    Obtener configuración de una dimensión específica
    
    Args:
        dimension: Nombre de la dimensión
        
    Returns:
        Dict: Configuración de la dimensión
    """
    return DIMENSIONES_CONFIG.get(dimension, {})


def validate_config() -> bool:
    """
    Validar que todas las configuraciones necesarias estén presentes
    
    Returns:
        bool: True si la configuración es válida
    """
    logger = logging.getLogger(__name__)
    
    try:
        # Validar configuración de BD
        db_config = get_db_config()
        required_keys = ['host', 'port', 'database', 'user', 'password']
        
        for key in required_keys:
            if not db_config.get(key):
                logger.error(f"Configuración de BD incompleta: falta {key}")
                return False
        
        logger.info("✓ Configuración validada correctamente")
        return True
        
    except Exception as e:
        logger.error(f"Error al validar configuración: {e}")
        return False