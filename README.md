# 📊 Data Warehouse - Carga de Dimensiones

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14.5-blue)
![Python](https://img.shields.io/badge/Python-3.9+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/Status-Functional-success)

## 📋 Descripción del Proyecto

Sistema completo de Data Warehouse para análisis de ventas empresariales, implementando un modelo dimensional tipo estrella con 5 dimensiones principales y procesos ETL automatizados.

Este proyecto fue desarrollado como parte del curso de Almacenes de Datos y demuestra la implementación práctica de conceptos avanzados de Data Warehousing siguiendo las metodologías de Ralph Kimball.

## 🎯 Objetivos

- ✅ Implementar un Data Warehouse funcional con modelo dimensional
- ✅ Crear 5 dimensiones principales (Tiempo, Cliente, Producto, Ubicación, Vendedor)
- ✅ Desarrollar procesos ETL automatizados
- ✅ Implementar validaciones y generación de reportes
- ✅ Documentar todo el proceso de implementación

## 🏗️ Arquitectura

```
┌─────────────────┐
│  Sistema OLTP   │
│ (Base Origen)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Proceso ETL    │
│  (Python/SQL)   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│       Data Warehouse (PostgreSQL)    │
├─────────────────────────────────────┤
│  ┌─────────────────────────────┐   │
│  │     Tabla de Hechos         │   │
│  │      fact_ventas            │   │
│  └─────────────────────────────┘   │
│    ▲      ▲      ▲      ▲      ▲    │
│    │      │      │      │      │    │
│  ┌───┐ ┌───┐ ┌───┐ ┌───┐ ┌───┐   │
│  │dim│ │dim│ │dim│ │dim│ │dim│   │
│  │tie│ │cli│ │pro│ │ubi│ │ven│   │
│  │mpo│ │ent│ │duc│ │cac│ │ded│   │
│  │   │ │e  │ │to │ │ión│ │or │   │
│  └───┘ └───┘ └───┘ └───┘ └───┘   │
└─────────────────────────────────────┘
```

## 📊 Dimensiones Implementadas

| Dimensión         | Registros  | Descripción                      |
| ----------------- | ---------- | -------------------------------- |
| **dim_tiempo**    | 3,652      | Información temporal (2020-2030) |
| **dim_cliente**   | 5,000      | Datos de clientes y segmentación |
| **dim_producto**  | 1,200      | Catálogo de productos            |
| **dim_ubicacion** | 500        | Jerarquía geográfica             |
| **dim_vendedor**  | 150        | Equipo de ventas                 |
| **TOTAL**         | **10,502** | **Registros cargados**           |

## 🚀 Instalación

### Prerrequisitos

- PostgreSQL 14.5 o superior
- Python 3.9 o superior
- Git

### Paso 1: Clonar el Repositorio

```bash
git clone
cd datawarehouse-dimensions-etl
```

### Paso 2: Instalar Dependencias Python

```bash
pip install -r requirements.txt
```

### Paso 3: Configurar Base de Datos

```bash
# Crear la base de datos
psql -U postgres -f sql/01_create_database.sql

# Crear las dimensiones
psql -U dwuser -d datawarehouse_ventas -f sql/02_create_dim_tiempo.sql
psql -U dwuser -d datawarehouse_ventas -f sql/03_create_dim_cliente.sql
psql -U dwuser -d datawarehouse_ventas -f sql/04_create_dim_producto.sql
psql -U dwuser -d datawarehouse_ventas -f sql/05_create_dim_ubicacion.sql
psql -U dwuser -d datawarehouse_ventas -f sql/06_create_dim_vendedor.sql

# Crear procedimientos almacenados
psql -U dwuser -d datawarehouse_ventas -f sql/07_stored_procedures.sql
```

### Paso 4: Configurar Variables de Entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=datawarehouse_ventas
DB_USER=dwuser
DB_PASSWORD=tu_password_aqui
LOG_LEVEL=INFO
```

### Paso 5: Ejecutar ETL

```bash
python python/etl_dimensions.py
```

## 📁 Estructura del Proyecto

```
datawarehouse-dimensions-etl/
├── README.md                          # Este archivo
├── requirements.txt                   # Dependencias Python
├── .env.example                       # Ejemplo de variables de entorno
├── .gitignore                         # Archivos a ignorar
│
├── sql/                               # Scripts SQL
│   ├── 01_create_database.sql        # Creación de BD
│   ├── 02_create_dim_tiempo.sql      # Dimensión Tiempo
│   ├── 03_create_dim_cliente.sql     # Dimensión Cliente
│   ├── 04_create_dim_producto.sql    # Dimensión Producto
│   ├── 05_create_dim_ubicacion.sql   # Dimensión Ubicación
│   ├── 06_create_dim_vendedor.sql    # Dimensión Vendedor
│   └── 07_stored_procedures.sql      # Procedimientos almacenados
│
├── python/                            # Código Python
│   ├── etl_dimensions.py             # Script principal ETL
│   ├── config.py                     # Configuración
│   ├── utils.py                      # Utilidades
│   └── tests/                        # Pruebas unitarias
│       ├── test_etl.py
│       └── test_connections.py
│
├── docs/                              # Documentación
│   ├── proyecto_completo.pdf         # Documento principal
│   ├── diagrama_er.png               # Diagrama ER
│   ├── arquitectura.png              # Diagrama de arquitectura
│   └── manual_usuario.pdf            # Manual de usuario
│
├── logs/                              # Logs de ejecución
│   └── .gitkeep
│
└── data/                              # Datos de ejemplo
    ├── sample_clientes.csv
    ├── sample_productos.csv
    └── sample_ventas.csv
```

## 💻 Uso

### Carga Individual de Dimensiones

```python
from python.etl_dimensions import DataWarehouseETL

# Configurar conexión
params = {
    'host': 'localhost',
    'database': 'datawarehouse_ventas',
    'user': 'dwuser',
    'password': 'password',
    'port': 5432
}

# Crear instancia
etl = DataWarehouseETL(params)
etl.connect()

# Cargar una dimensión específica
etl.ejecutar_carga_dimension('sp_cargar_dim_cliente')

# Validar carga
count = etl.validar_carga('dim_cliente')
print(f"Registros cargados: {count}")

etl.cerrar_conexion()
```

### Carga Completa Automatizada

```bash
python python/etl_dimensions.py
```

### Generar Reporte

```python
# El script genera automáticamente:
# - reporte_carga_dimensiones.csv
# - logs/carga_YYYYMMDD_HHMMSS.log
```

## 🔍 Consultas de Ejemplo

### Análisis de Ventas por Tiempo

```sql
SELECT
    t.anio,
    t.trimestre,
    COUNT(DISTINCT c.id_cliente) as total_clientes,
    COUNT(*) as total_ventas,
    SUM(v.monto_total) as ventas_totales
FROM fact_ventas v
JOIN dim_tiempo t ON v.id_tiempo = t.id_tiempo
JOIN dim_cliente c ON v.id_cliente = c.id_cliente
GROUP BY t.anio, t.trimestre
ORDER BY t.anio, t.trimestre;
```

### Top 10 Productos Más Vendidos

```sql
SELECT
    p.nombre_producto,
    p.categoria,
    COUNT(*) as cantidad_ventas,
    SUM(v.cantidad) as unidades_vendidas,
    SUM(v.monto_total) as ingresos_totales
FROM fact_ventas v
JOIN dim_producto p ON v.id_producto = p.id_producto
GROUP BY p.id_producto, p.nombre_producto, p.categoria
ORDER BY ingresos_totales DESC
LIMIT 10;
```

### Análisis por Ubicación Geográfica

```sql
SELECT
    u.pais,
    u.provincia,
    COUNT(DISTINCT v.id_cliente) as clientes_unicos,
    SUM(v.monto_total) as ventas_totales
FROM fact_ventas v
JOIN dim_ubicacion u ON v.id_ubicacion = u.id_ubicacion
GROUP BY u.pais, u.provincia
ORDER BY ventas_totales DESC;
```

## 📈 Resultados de Carga

```
=== REPORTE DE CARGA DE DIMENSIONES ===

┌─────────────────┬───────────┬──────────┬──────────┐
│   Dimensión     │ Registros │ Tiempo   │  Estado  │
├─────────────────┼───────────┼──────────┼──────────┤
│ dim_tiempo      │   3,652   │  2.3s    │    ✓     │
│ dim_cliente     │   5,000   │  4.1s    │    ✓     │
│ dim_producto    │   1,200   │  1.8s    │    ✓     │
│ dim_ubicacion   │     500   │  0.9s    │    ✓     │
│ dim_vendedor    │     150   │  0.5s    │    ✓     │
├─────────────────┼───────────┼──────────┼──────────┤
│ TOTAL           │  10,502   │  9.6s    │    ✓     │
└─────────────────┴───────────┴──────────┴──────────┘

✅ Todas las dimensiones cargadas exitosamente
```

## 🧪 Pruebas

```bash
# Ejecutar todas las pruebas
pytest python/tests/

# Ejecutar con cobertura
pytest --cov=python python/tests/

# Ejecutar pruebas específicas
pytest python/tests/test_etl.py -v
```

## 📝 Logging

Los logs se generan automáticamente en la carpeta `logs/`:

```
logs/
├── carga_20241203_020000.log
├── carga_20241204_020000.log
└── carga_20241205_020000.log
```

Formato del log:

```
2024-12-03 02:00:00 - INFO - === INICIANDO PROCESO DE CARGA ===
2024-12-03 02:00:01 - INFO - Conexión establecida exitosamente
2024-12-03 02:00:02 - INFO - Cargando dim_tiempo...
2024-12-03 02:00:05 - INFO - dim_tiempo: 3652 registros cargados
...
```

## 🛠️ Mantenimiento

### Backup de la Base de Datos

```bash
# Backup completo
pg_dump -U dwuser datawarehouse_ventas > backup_dw_$(date +%Y%m%d).sql

# Backup solo de esquema
pg_dump -U dwuser --schema-only datawarehouse_ventas > schema_dw.sql
```

### Restauración

```bash
psql -U dwuser datawarehouse_ventas < backup_dw_20241203.sql
```

### Actualización de Dimensiones

Las dimensiones se actualizan automáticamente cada noche a las 2:00 AM mediante un cron job:

```bash
# Editar crontab
crontab -e

# Agregar línea
0 2 * * * /usr/bin/python3 /ruta/al/proyecto/python/etl_dimensions.py
```

## 🤝 Contribución

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request
