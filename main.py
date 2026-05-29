import time
import re
from sqlalchemy import text
from database import engine_target

# Importar las funciones de dimensiones
from etl_dimensions import (
    load_dim_date,
    load_dim_geography,
    load_dim_product,
    load_dim_employee,
    load_dim_customer,
    load_dim_promotion,
    load_dim_scrap_reason
)

# Importar las funciones de hechos
from etl_facts import (
    load_fact_sales,
    load_fact_inventory,
    load_fact_work_order,
    load_fact_bom
)

# Importar función de verificación
from verify_etl import verify_data

def reset_dwh():
    print("🧹 Limpiando y recreando el esquema del Data Warehouse...")
    try:
        with open('create_dwh_schema.sql', 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Separar por la palabra clave GO en su propia línea (insensible a mayúsculas/minúsculas)
        statements = re.split(r'^\s*GO\s*$', sql_script, flags=re.MULTILINE | re.IGNORECASE)
        
        with engine_target.begin() as conn:
            for statement in statements:
                statement = statement.strip()
                if statement:
                    conn.execute(text(statement))
        print("✅ Esquema recreado con éxito (Tablas limpias).\n")
    except Exception as e:
        print(f"❌ Error al recrear el esquema del DWH: {e}")
        raise e

def run_etl_pipeline():
    start_time = time.time()
    print("=========================================")
    print("🚀 INICIANDO PIPELINE ETL (AdventureWorks)")
    print("=========================================\n")

    # Limpiar base de datos destino para permitir re-ejecución sin duplicados
    reset_dwh()

    try:
        # FASE 1: Dimensiones (Catálogos)
        print("▶ FASE 1: Carga de Dimensiones")
        print("-" * 40)
        load_dim_date()
        load_dim_geography()
        load_dim_product()
        load_dim_employee()
        load_dim_customer()
        load_dim_promotion()
        load_dim_scrap_reason()
        print("✅ FASE 1 COMPLETADA CON ÉXITO\n")

        # FASE 2: Tablas de Hechos (Eventos transaccionales)
        print("▶ FASE 2: Carga de Hechos")
        print("-" * 40)
        load_fact_sales()
        load_fact_inventory()
        load_fact_work_order()
        load_fact_bom()
        print("✅ FASE 2 COMPLETADA CON ÉXITO\n")

    except Exception as e:
        print("\n❌ ERROR GRAVE EN EL PIPELINE ETL:")
        print(e)
        return

    end_time = time.time()
    elapsed_minutes = (end_time - start_time) / 60
    
    print("=========================================")
    print(f"🎉 PIPELINE ETL FINALIZADO EXITOSAMENTE")
    print(f"⏱️ Tiempo total de ejecución: {elapsed_minutes:.2f} minutos")
    print("=========================================\n")

    # Ejecución opcional de la auditoría
    respuesta = input("¿Deseas ejecutar la auditoría de integridad de datos ahora? (s/n): ")
    if respuesta.lower() == 's':
        verify_data()
    else:
        print("Auditoría omitida. ¡Proceso completado!")

if __name__ == "__main__":
    run_etl_pipeline()
