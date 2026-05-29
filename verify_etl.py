import pandas as pd
from database import engine_source, engine_target

def verify_data():
    print("=========================================")
    print("🔍 INICIANDO AUDITORÍA DE DATOS (ETL CHECK)")
    print("=========================================\n")

    checks = [
        {
            "name": "Ventas (FactSales vs SalesOrderDetail)",
            "query_source": "SELECT COUNT(*) as count FROM Sales.SalesOrderDetail",
            "query_target": "SELECT COUNT(*) as count FROM FactSales"
        },
        {
            "name": "Productos (DimProduct vs Product)",
            "query_source": "SELECT COUNT(*) as count FROM Production.Product",
            "query_target": "SELECT COUNT(*) as count FROM DimProduct"
        },
        {
            "name": "Clientes (DimCustomer vs Customer)",
            "query_source": "SELECT COUNT(*) as count FROM Sales.Customer",
            "query_target": "SELECT COUNT(*) as count FROM DimCustomer"
        },
        {
            "name": "Inventario (FactInventory vs ProductInventory)",
            "query_source": "SELECT COUNT(*) as count FROM Production.ProductInventory",
            "query_target": "SELECT COUNT(*) as count FROM FactInventory"
        },
        {
            "name": "Manufactura (FactWorkOrder vs WorkOrder)",
            "query_source": "SELECT COUNT(*) as count FROM Production.WorkOrder",
            "query_target": "SELECT COUNT(*) as count FROM FactWorkOrder"
        },
        {
            "name": "Componentes (FactBillOfMaterials vs BOM)",
            "query_source": "SELECT COUNT(*) as count FROM Production.BillOfMaterials",
            "query_target": "SELECT COUNT(*) as count FROM FactBillOfMaterials"
        }
    ]

    all_passed = True

    for check in checks:
        print(f"Comprobando: {check['name']}")
        
        # Ejecutar en Origen
        df_src = pd.read_sql(check['query_source'], engine_source)
        count_src = df_src.iloc[0]['count']
        
        # Ejecutar en Destino
        df_tgt = pd.read_sql(check['query_target'], engine_target)
        count_tgt = df_tgt.iloc[0]['count']
        
        if count_src == count_tgt:
            print(f"   ✅ ÉXITO: Origen ({count_src}) == Destino ({count_tgt})")
        else:
            print(f"   ❌ ERROR: Origen ({count_src}) != Destino ({count_tgt})")
            all_passed = False
        print("-" * 40)

    # Validación Financiera Adicional
    print("\n💰 VALIDACIÓN FINANCIERA (Monto Total de Ventas sin impuestos)")
    query_money_src = "SELECT SUM(CAST(LineTotal AS DECIMAL(18, 2))) as total FROM Sales.SalesOrderDetail"
    query_money_tgt = "SELECT SUM(SalesAmount) as total FROM FactSales"
    
    val_src = pd.read_sql(query_money_src, engine_source).iloc[0]['total']
    val_tgt = pd.read_sql(query_money_tgt, engine_target).iloc[0]['total']
    
    # Redondear para evitar problemas de flotantes pequeños
    val_src_round = round(float(val_src), 2) if val_src else 0
    val_tgt_round = round(float(val_tgt), 2) if val_tgt else 0
    
    if val_src_round == val_tgt_round:
        print(f"   ✅ ÉXITO: El dinero cuadra a la perfección (${val_src_round:,.2f})")
    else:
        print(f"   ❌ ERROR: Diferencia financiera. Origen (${val_src_round:,.2f}) vs Destino (${val_tgt_round:,.2f})")
        all_passed = False

    print("\n=========================================")
    if all_passed:
        print("🎉 RESULTADO FINAL: Tu ETL es 100% íntegro.")
    else:
        print("⚠️ RESULTADO FINAL: Hay discrepancias de datos.")
    print("=========================================")

if __name__ == "__main__":
    verify_data()
