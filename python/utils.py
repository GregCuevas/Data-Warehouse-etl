"""
Módulo de Utilidades
====================
Funciones auxiliares para el proceso ETL
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


def format_duration(seconds: float) -> str:
    """
    Formatear duración en segundos a formato legible
    
    Args:
        seconds: Duración en segundos
        
    Returns:
        str: Duración formateada
    """
    if seconds < 60:
        return f"{seconds:.2f} segundos"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.2f} minutos"
    else:
        hours = seconds / 3600
        return f"{hours:.2f} horas"


def format_number(number: int) -> str:
    """
    Formatear número con separadores de miles
    
    Args:
        number: Número a formatear
        
    Returns:
        str: Número formateado
    """
    return f"{number:,}"


def calculate_percentage(part: int, total: int) -> float:
    """
    Calcular porcentaje
    
    Args:
        part: Parte del total
        total: Total
        
    Returns:
        float: Porcentaje
    """
    if total == 0:
        return 0.0
    return round((part / total) * 100, 2)


def generate_report_html(df: pd.DataFrame, execution_stats: Dict, filename: str):
    """
    Generar reporte HTML con estilos
    
    Args:
        df: DataFrame con los datos
        execution_stats: Estadísticas de ejecución
        filename: Nombre del archivo de salida
    """
    try:
        html_content = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte de Carga DW - {datetime.now().strftime('%Y-%m-%d %H:%M')}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
        }}
        .header p {{
            margin: 10px 0 0 0;
            opacity: 0.9;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .stat-card h3 {{
            margin: 0 0 10px 0;
            color: #667eea;
            font-size: 1.1em;
        }}
        .stat-card .value {{
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }}
        .content {{
            padding: 30px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th {{
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #e0e0e0;
        }}
        tr:hover {{
            background: #f5f5f5;
        }}
        .status-ok {{
            color: #28a745;
            font-weight: bold;
        }}
        .status-error {{
            color: #dc3545;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            padding: 20px;
            background: #f8f9fa;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Reporte de Carga - Data Warehouse</h1>
            <p>Generado el: {datetime.now().strftime('%d/%m/%Y a las %H:%M:%S')}</p>
        </div>
        
        <div class="stats">
"""
        
        # Calcular estadísticas generales
        total_registros = sum(stats['registros'] for stats in execution_stats.values())
        total_duracion = sum(stats['duracion'] for stats in execution_stats.values())
        exitosas = sum(1 for stats in execution_stats.values() if stats['estado'] == 'EXITOSO')
        
        html_content += f"""
            <div class="stat-card">
                <h3>Total Registros</h3>
                <div class="value">{format_number(total_registros)}</div>
            </div>
            <div class="stat-card">
                <h3>Dimensiones Cargadas</h3>
                <div class="value">{exitosas}/{len(execution_stats)}</div>
            </div>
            <div class="stat-card">
                <h3>Tiempo Total</h3>
                <div class="value">{format_duration(total_duracion)}</div>
            </div>
        </div>
        
        <div class="content">
            <h2>Detalle por Dimensión</h2>
            <table>
                <thead>
                    <tr>
                        <th>Dimensión</th>
                        <th>Registros</th>
                        <th>Duración</th>
                        <th>Estado</th>
                    </tr>
                </thead>
                <tbody>
"""
        
        for dimension, stats in execution_stats.items():
            estado_class = 'status-ok' if stats['estado'] == 'EXITOSO' else 'status-error'
            html_content += f"""
                    <tr>
                        <td><strong>{dimension}</strong></td>
                        <td>{format_number(stats['registros'])}</td>
                        <td>{format_duration(stats['duracion'])}</td>
                        <td class="{estado_class}">{stats['estado']}</td>
                    </tr>
"""
        
        html_content += """
                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>Data Warehouse - Sistema de Ventas</p>
           
        </div>
    </div>
</body>
</html>
"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"✓ Reporte HTML generado: {filename}")
        
    except Exception as e:
        logger.error(f"Error al generar reporte HTML: {e}")


def send_email_notification(subject: str, body: str, config: Dict) -> bool:
    """
    Enviar notificación por email
    
    Args:
        subject: Asunto del email
        body: Cuerpo del mensaje
        config: Configuración de email
        
    Returns:
        bool: True si el envío fue exitoso
    """
    if not config.get('enabled', False):
        logger.debug("Notificaciones por email deshabilitadas")
        return False
    
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        msg = MIMEMultipart()
        msg['From'] = config['sender']
        msg['To'] = ', '.join(config['recipients'])
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'html'))
        
        with smtplib.SMTP(config['smtp_server'], config['smtp_port']) as server:
            server.starttls()
            server.login(config['sender'], config['password'])
            server.send_message(msg)
        
        logger.info("✓ Notificación enviada por email")
        return True
        
    except Exception as e:
        logger.error(f"Error al enviar email: {e}")
        return False


def validate_data_quality(df: pd.DataFrame, dimension: str) -> Dict[str, Any]:
    """
    Validar calidad de datos
    
    Args:
        df: DataFrame con los datos
        dimension: Nombre de la dimensión
        
    Returns:
        Dict: Resultados de validación
    """
    results = {
        'dimension': dimension,
        'total_rows': len(df),
        'null_counts': {},
        'duplicate_counts': {},
        'issues': []
    }
    
    # Verificar valores nulos
    null_counts = df.isnull().sum()
    results['null_counts'] = null_counts[null_counts > 0].to_dict()
    
    # Verificar duplicados en columnas clave
    if 'id' in df.columns:
        duplicates = df['id'].duplicated().sum()
        if duplicates > 0:
            results['issues'].append(f"Se encontraron {duplicates} IDs duplicados")
    
    return results


def create_backup(conn, schema: str, tables: List[str], backup_dir: str = 'backups'):
    """
    Crear respaldo de tablas
    
    Args:
        conn: Conexión a la base de datos
        schema: Esquema de las tablas
        tables: Lista de tablas a respaldar
        backup_dir: Directorio para los respaldos
    """
    import os
    
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    for table in tables:
        try:
            query = f"SELECT * FROM {schema}.{table}"
            df = pd.read_sql(query, conn)
            
            backup_file = os.path.join(backup_dir, f"{table}_{timestamp}.csv")
            df.to_csv(backup_file, index=False)
            
            logger.info(f"✓ Backup creado: {backup_file}")
            
        except Exception as e:
            logger.error(f"Error al crear backup de {table}: {e}")