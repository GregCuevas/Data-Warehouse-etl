"""
ETL Script - Data Warehouse Dimensions Loader
==============================================
Autor: Equipo DW
Fecha: 2024-12-03
Descripción: Script principal para la carga de dimensiones del Data Warehouse
"""

import psycopg2
from psycopg2 import sql, extras
import pandas as pd
from datetime import datetime
import logging
import sys
import os
from typing import Dict, List, Optional
import time

# Importar módulos locales
from config import get_db_config, setup_logging
from utils import format_duration, generate_report_html

# Configurar logging
logger = setup_logging()


class DataWarehouseETL:
    """
    Clase principal para gestionar el proceso ETL del Data Warehouse
    """
    
    def __init__(self, connection_params: Dict[str, str]):
        """
        Inicializar la clase ETL
        
        Args:
            connection_params: Diccionario con parámetros de conexión
        """
        self.conn_params = connection_params
        self.conn = None
        self.cursor = None
        self.execution_stats = {}
        
    def connect(self) -> bool:
        """
        Establecer conexión con la base de datos
        
        Returns:
            bool: True si la conexión fue exitosa
        """
        try:
            self.conn = psycopg2.connect(**self.conn_params)
            self.cursor = self.conn.cursor(cursor_factory=extras.RealDictCursor)
            logger.info("✓ Conexión establecida exitosamente")
            logger.info(f"  Base de datos: {self.conn_params['database']}")
            logger.info(f"  Host: {self.conn_params['host']}")
            return True
        except psycopg2.Error as e:
            logger.error(f"✗ Error al conectar a la base de datos: {e}")
            return False
    
    def ejecutar_carga_dimension(self, nombre_sp: str, dimension: str) -> bool:
        """
        Ejecutar procedimiento almacenado de carga de dimensión
        
        Args:
            nombre_sp: Nombre del stored procedure
            dimension: Nombre de la dimensión
            
        Returns:
            bool: True si la ejecución fue exitosa
        """
        inicio = time.time()
        
        try:
            logger.info(f"→ Ejecutando: {nombre_sp}")
            
            # Ejecutar procedimiento almacenado
            self.cursor.execute(f"CALL {nombre_sp}()")
            self.conn.commit()
            
            duracion = time.time() - inicio
            
            # Obtener conteo de registros
            self.cursor.execute(f"SELECT COUNT(*) as count FROM dw.{dimension}")
            resultado = self.cursor.fetchone()
            registros = resultado['count'] if resultado else 0
            
            # Guardar estadísticas
            self.execution_stats[dimension] = {
                'registros': registros,
                'duracion': duracion,
                'estado': 'EXITOSO'
            }
            
            logger.info(f"✓ {dimension}: {registros:,} registros cargados")
            logger.info(f"  Tiempo: {format_duration(duracion)}")
            
            return True
            
        except psycopg2.Error as e:
            self.conn.rollback()
            duracion = time.time() - inicio
            
            self.execution_stats[dimension] = {
                'registros': 0,
                'duracion': duracion,
                'estado': 'ERROR',
                'mensaje': str(e)
            }
            
            logger.error(f"✗ Error en {nombre_sp}: {e}")
            return False
    
    def cargar_todas_dimensiones(self) -> Dict[str, bool]:
        """
        Cargar todas las dimensiones del Data Warehouse
        
        Returns:
            Dict: Diccionario con resultados de cada dimensión
        """
        logger.info("")
        logger.info("=" * 70)
        logger.info("INICIANDO CARGA DE DIMENSIONES DEL DATA WAREHOUSE")
        logger.info("=" * 70)
        logger.info("")
        
        inicio_total = time.time()
        
        # Lista de dimensiones a cargar (en orden)
        dimensiones = [
            ('dw.sp_cargar_dim_tiempo', 'dim_tiempo'),
            ('dw.sp_cargar_dim_ubicacion', 'dim_ubicacion'),
            ('dw.sp_cargar_dim_cliente', 'dim_cliente'),
            ('dw.sp_cargar_dim_producto', 'dim_producto'),
            ('dw.sp_cargar_dim_vendedor', 'dim_vendedor')
        ]
        
        resultados = {}
        
        for idx, (sp, dimension) in enumerate(dimensiones, 1):
            logger.info(f"[{idx}/{len(dimensiones)}] {dimension.upper()}")
            logger.info("-" * 70)
            
            resultado = self.ejecutar_carga_dimension(sp, dimension)
            resultados[dimension] = resultado
            
            logger.info("")
        
        duracion_total = time.time() - inicio_total
        
        # Resumen final
        logger.info("=" * 70)
        logger.info("RESUMEN DE CARGA")
        logger.info("=" * 70)
        
        total_registros = sum(
            stats['registros'] 
            for stats in self.execution_stats.values()
        )
        
        exitosas = sum(1 for r in resultados.values() if r)
        fallidas = len(resultados) - exitosas
        
        logger.info(f"✓ Dimensiones cargadas exitosamente: {exitosas}")
        logger.info(f"✗ Dimensiones con errores: {fallidas}")
        logger.info(f"📊 Total de registros cargados: {total_registros:,}")
        logger.info(f"⏱  Tiempo total de ejecución: {format_duration(duracion_total)}")
        logger.info("=" * 70)
        
        return resultados
    
    def validar_carga(self, tabla: str) -> Optional[int]:
        """
        Validar conteo de registros cargados
        
        Args:
            tabla: Nombre de la tabla a validar
            
        Returns:
            int: Cantidad de registros o None si hay error
        """
        try:
            self.cursor.execute(f"SELECT COUNT(*) as count FROM dw.{tabla}")
            resultado = self.cursor.fetchone()
            count = resultado['count'] if resultado else 0
            
            logger.info(f"Validación {tabla}: {count:,} registros")
            return count
            
        except psycopg2.Error as e:
            logger.error(f"Error al validar {tabla}: {e}")
            return None
    
    def generar_reporte(self) -> pd.DataFrame:
        """
        Generar reporte de carga en formato DataFrame
        
        Returns:
            DataFrame: Reporte de carga
        """
        logger.info("")
        logger.info("Generando reporte de carga...")
        
        try:
            # Consultar función de reporte
            self.cursor.execute("SELECT * FROM dw.fn_reporte_carga()")
            resultados = self.cursor.fetchall()
            
            # Convertir a DataFrame
            df = pd.DataFrame(resultados)
            
            # Agregar información de timing
            if self.execution_stats:
                timing_data = []
                for dim, stats in self.execution_stats.items():
                    timing_data.append({
                        'dimension': dim,
                        'duracion_segundos': round(stats['duracion'], 2),
                        'estado': stats['estado']
                    })
                
                df_timing = pd.DataFrame(timing_data)
                df = df.merge(df_timing, on='dimension', how='left')
            
            # Guardar a CSV
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            csv_filename = f'reporte_carga_{timestamp}.csv'
            df.to_csv(csv_filename, index=False, encoding='utf-8')
            logger.info(f"✓ Reporte CSV generado: {csv_filename}")
            
            # Generar HTML
            html_filename = f'reporte_carga_{timestamp}.html'
            generate_report_html(df, self.execution_stats, html_filename)
            logger.info(f"✓ Reporte HTML generado: {html_filename}")
            
            return df
            
        except Exception as e:
            logger.error(f"Error al generar reporte: {e}")
            return pd.DataFrame()
    
    def verificar_integridad(self) -> bool:
        """
        Verificar integridad de los datos cargados
        
        Returns:
            bool: True si todas las verificaciones pasaron
        """
        logger.info("")
        logger.info("Verificando integridad de datos...")
        logger.info("-" * 70)
        
        try:
            self.cursor.execute("SELECT * FROM dw.fn_verificar_integridad()")
            resultados = self.cursor.fetchall()
            
            todas_ok = True
            for resultado in resultados:
                verificacion = resultado['verificacion']
                estado = resultado['resultado']
                detalles = resultado['detalles']
                
                if estado == 'OK':
                    logger.info(f"✓ {verificacion}: {estado}")
                else:
                    logger.warning(f"✗ {verificacion}: {estado} - {detalles}")
                    todas_ok = False
            
            logger.info("-" * 70)
            
            if todas_ok:
                logger.info("✓ Todas las verificaciones de integridad pasaron")
            else:
                logger.warning("⚠ Algunas verificaciones fallaron")
            
            return todas_ok
            
        except Exception as e:
            logger.error(f"Error en verificación de integridad: {e}")
            return False
    
    def cerrar_conexion(self):
        """Cerrar conexión con la base de datos"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
            logger.info("✓ Conexión cerrada")


def main():
    """
    Función principal del script
    """
    try:
        # Obtener configuración
        config = get_db_config()
        
        # Crear instancia de ETL
        etl = DataWarehouseETL(config)
        
        # Conectar a la base de datos
        if not etl.connect():
            logger.error("No se pudo establecer conexión. Abortando.")
            sys.exit(1)
        
        # Cargar todas las dimensiones
        resultados = etl.cargar_todas_dimensiones()
        
        # Verificar integridad
        etl.verificar_integridad()
        
        # Generar reporte
        reporte = etl.generar_reporte()
        
        # Mostrar resumen
        if not reporte.empty:
            logger.info("")
            logger.info("REPORTE DETALLADO:")
            logger.info("")
            print(reporte.to_string(index=False))
        
        # Cerrar conexión
        etl.cerrar_conexion()
        
        # Determinar código de salida
        if all(resultados.values()):
            logger.info("")
            logger.info("✓ PROCESO COMPLETADO EXITOSAMENTE")
            sys.exit(0)
        else:
            logger.warning("")
            logger.warning("⚠ PROCESO COMPLETADO CON ERRORES")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.warning("")
        logger.warning("✗ Proceso interrumpido por el usuario")
        sys.exit(2)
        
    except Exception as e:
        logger.error(f"✗ Error inesperado: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()