import os
from sqlalchemy import create_engine
from dotenv import load_dotenv

# 1. Cargar las credenciales
load_dotenv()

SERVER = os.getenv('DB_SERVER')
USER = os.getenv('DB_USER')
PASS = os.getenv('DB_PASS')
DB_SOURCE = os.getenv('DB_SOURCE')
DB_TARGET = os.getenv('DB_TARGET')

# 2. Construir las rutas de conexión usando pymssql (evita los errores de ODBC)
conn_str_source = f"mssql+pymssql://{USER}:{PASS}@{SERVER}/{DB_SOURCE}"
conn_str_target = f"mssql+pymssql://{USER}:{PASS}@{SERVER}/{DB_TARGET}"

# 3. Crear los motores
engine_source = create_engine(conn_str_source)
engine_target = create_engine(conn_str_target)

def test_connection():
    print("Probando módulo de base de datos con pymssql...")
    try:
        with engine_source.connect() as conn:
            print(f"✅ Motor Origen conectado a: {DB_SOURCE}")
        with engine_target.connect() as conn:
            print(f"✅ Motor Destino conectado a: {DB_TARGET}")
    except Exception as e:
        print("❌ Error de conexión:")
        print(e)

if __name__ == "__main__":
    test_connection()