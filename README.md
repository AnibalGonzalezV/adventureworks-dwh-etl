# AdventureWorks Data Warehouse ETL

Este proyecto contiene el proceso de Extracción, Transformación y Carga (ETL) para convertir la base de datos transaccional de pruebas `AdventureWorks` (OLTP) en un Data Warehouse (OLAP) optimizado para Inteligencia de Negocios y creación de reportes.

## 📋 Requisitos Previos

Para ejecutar este proyecto en tu entorno local necesitas tener instalado:
- **Docker Desktop** (Asegúrate de que el motor de Docker esté en ejecución).
- **Python 3.9 o superior**.
- Opcional: Un cliente SQL como DBeaver o SSMS.

> **Importante:** El archivo `script.sql` original de la base de datos (~543MB) no se incluye en este repositorio por límites de tamaño de GitHub. Debes solicitar este archivo al administrador del proyecto y colocarlo en la raíz de esta carpeta antes de comenzar.

## 🚀 Guía de Instalación y Ejecución

Sigue estos pasos en orden para levantar todo el entorno desde cero:

### 1. Levantar el Servidor de Base de Datos (Docker)
Abre una terminal en la raíz del proyecto y levanta el contenedor de SQL Server 2022:
```bash
docker compose up -d
```

### 2. Importar la Base de Datos Origen (OLTP)
Asegúrate de que el archivo `script.sql` está en tu carpeta y ejecuta el script de PowerShell para crear la base de datos `AW-Transact` (Esto puede tardar varios minutos):
```powershell
.\import_db.ps1
```

### 3. Configurar Credenciales
Crea un archivo llamado `.env` en la raíz del proyecto (este archivo está ignorado por git por seguridad) y añade lo siguiente:
```env
DB_SERVER=localhost
DB_USER=sa
DB_PASS=SuperStrongPassword123!
DB_SOURCE=AW-Transact
DB_TARGET=AW_DataWarehouse
```

### 4. Crear el Data Warehouse (OLAP)
Para crear la estructura vacía del Data Warehouse (`AW_DataWarehouse`) con todas sus dimensiones y tablas de hechos, ejecuta este comando en tu terminal:
```bash
docker exec sqlserver_aw /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "SuperStrongPassword123!" -C -i "/docker-entrypoint-initdb.d/create_dwh_schema.sql"
```

### 5. Configurar Python y Ejecutar el ETL
Crea un entorno virtual (recomendado) e instala las dependencias:
```bash
pip install -r requirements.txt
```

A continuación, ejecuta el orquestador principal del ETL. Asegúrate de forzar el formato UTF-8 para evitar errores de consola en Windows:
```powershell
$env:PYTHONUTF8=1
python main.py
```
El script maestro se encargará de ejecutar ordenadamente la extracción de Dimensiones y Hechos. Al finalizar la carga (tarda un par de minutos), el script te preguntará automáticamente si deseas ejecutar una auditoría de integridad para comprobar que no hubo duplicaciones ni datos perdidos.

## 📊 Estructura del Data Warehouse
El esquema estrella final consta de 11 tablas diseñadas para responder preguntas de 3 perspectivas: Clientes, Procesos de Manufactura y Ventas.

- **Hechos:** `FactSales`, `FactWorkOrder`, `FactInventory`, `FactBillOfMaterials`.
- **Dimensiones:** `DimDate`, `DimGeography`, `DimProduct`, `DimEmployee`, `DimCustomer`, `DimPromotion`, `DimScrapReason`.
