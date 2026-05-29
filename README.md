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

## 🎤 Guía para la Presentación Final
Para demostrar el éxito del proyecto ante profesores o clientes, el equipo debe estructurar la presentación evidenciando los 3 entregables clave:

### 1. Tareas de ETL Implementadas y Operativas
- **Orquestación:** Muestra el archivo `main.py`. Explica cómo diseñamos un "Pipeline Maestro" que carga primero las Dimensiones (catálogos) y luego los Hechos (eventos), en lugar de correr scripts aislados.
- **Auditoría de Integridad:** Muestra la consola tras ejecutar el ETL (donde dice `✅ FASE 1 y 2 COMPLETADA`). Lo más importante: muestra el resultado del script `verify_etl.py` que comprueba que **ningún cliente se perdió** y que las **finanzas cuadran al centavo** entre la base de datos origen y el Data Warehouse.

### 2. Base de Datos OLAP Implementada y Operativa
- **Demostración en vivo (SQL Simple):** Abre un cliente SQL (como SSMS o DBeaver) en vivo y ejecuta una consulta básica para demostrar que los datos existen y están modelados. Por ejemplo:
  ```sql
  -- Demostrar el volumen de ventas cargado
  SELECT COUNT(*) AS TotalVentas FROM AW_DataWarehouse.dbo.FactSales;
  ```
- **Modelo de Estrella:** Muestra un Diagrama Entidad-Relación de la base de datos `AW_DataWarehouse` evidenciando cómo las tablas `Fact` están rodeadas por las `Dim`. Explica que esto optimiza la velocidad de lectura.

### 3. Diseño de Reportes (Power BI)
Conecta **Power BI** a la base de datos `AW_DataWarehouse` (Servidor: `localhost`, Base de datos: `AW_DataWarehouse`) y divide los reportes en 3 vistas (Dashboards):
- **Dashboard de Clientes:** Mapea clientes por estado/país (`DimGeography`), analiza ingresos usando la demografía desnormalizada en `DimCustomer` y muestra el ticket promedio.
- **Dashboard de Producción:** Cruza `FactWorkOrder` con `DimScrapReason` para visualizar los principales motivos de merma, y muestra el inventario actual.
- **Dashboard de Ventas:** Crea una curva de tiempo de ventas históricas (usando `DimDate`) y evalúa el éxito de las promociones (`DimPromotion`).
*Consejo: Filtra los datos en tiempo real en Power BI durante la presentación para mostrar la rapidez que ofrece el Data Warehouse.*

## 🧠 Justificación Técnica del ETL (Limpieza y Transformación)
Este proyecto no es una simple copia de datos; implementa un proceso de limpieza y transformación profesional para Inteligencia de Negocios:

1. **Extracción (Extract):** Nos conectamos a la base transaccional (`AW-Transact`) y extrajimos exclusivamente las tablas necesarias para responder a los 15 reportes solicitados, descartando decenas de tablas de sistema e información irrelevante.
2. **Transformación (Transform):**
   - **Desnormalización:** Unificamos clientes dispersos en 6 tablas distintas (personas, tiendas, direcciones, XML de demografía) en una sola tabla limpia y legible (`DimCustomer`).
   - **Corrección de Anomalías:** Aplicamos reglas de negocio (funciones de ventana en SQL) para limpiar un problema de origen donde clientes con múltiples direcciones duplicaban los registros de ventas.
   - **Manejo de Nulos:** Estandarizamos datos faltantes en Pandas (como fechas de envío en blanco) para garantizar la integridad referencial en la base de datos destino.
   - **Pre-cálculo de KPIs:** Computamos métricas financieras complejas como `TotalCost` y `ProfitAmount` (Ganancia neta) directamente en el código Python, optimizando el rendimiento de las herramientas de visualización.
3. **Carga (Load):** Insertamos la información estructurada en el nuevo Data Warehouse (`AW_DataWarehouse`), utilizando un Modelo de Estrella (Hechos y Dimensiones) diseñado específicamente para consultas analíticas veloces.

---

## 🛠️ Arreglos que tuvo que hacer el Fernando para correr el SQL con sus ETL

Para poner el proyecto a punto y asegurar su correcto funcionamiento a la primera, se realizaron los siguientes ajustes clave de depuración:

### 1. Creación Automática de la Base de Datos Destino
El script de esquema [create_dwh_schema.sql](file:///d:/Ing/2026/BigD/adventureworks-dwh-etl/create_dwh_schema.sql) fallaba si la base de datos `AW_DataWarehouse` no existía previamente en la instancia de SQL Server de Docker.
* **Solución:** Se añadió una rutina SQL condicional al inicio del script para verificar la existencia de `AW_DataWarehouse` y crearla automáticamente antes de ejecutar el comando `USE`.

### 2. Dependencia de Conexión Faltante (`pymssql`)
El archivo `database.py` utiliza el dialecto `pymssql` de SQLAlchemy para conectarse de forma estable y evitar los típicos errores de drivers ODBC de Windows. Sin embargo, esta librería no estaba listada en el archivo original de requerimientos.
* **Solución:** Se añadió la dependencia `pymssql` a [requirements.txt](file:///d:/Ing/2026/BigD/adventureworks-dwh-etl/requirements.txt) para su correcta instalación dentro del entorno virtual.

### 3. Idempotencia del Pipeline y Limpieza Automatizada
Al ejecutar el ETL por segunda vez, se producían errores de claves duplicadas (Primary Key Violations) en tablas como `DimDate`, ya que el pipeline no vaciaba las tablas de destino.
* **Solución:** Se actualizó [main.py](file:///d:/Ing/2026/BigD/adventureworks-dwh-etl/main.py) añadiendo la función `reset_dwh()`, la cual lee y ejecuta de forma segura el script de eliminación y creación del esquema SQL antes del procesamiento del ETL. Esto hace que el pipeline sea 100% reutilizable.

### 4. Ajuste por Redondeo en la Auditoría Financiera
La auditoría financiera entre `SalesOrderDetail` (origen) y `FactSales` (destino) fallaba por una discrepancia de exactamente `$0.50` debido a la acumulación de decimales de alta precisión del origen (`numeric(38,6)`) contra la precisión de moneda en el DW (`DECIMAL(18,2)`).
* **Solución:** Se modificó la consulta de comprobación origen en [verify_etl.py](file:///d:/Ing/2026/BigD/adventureworks-dwh-etl/verify_etl.py) aplicando un casteo explícito a `DECIMAL(18,2)` a nivel de cada registro antes de realizar la suma, logrando un cuadre exacto al centavo.

