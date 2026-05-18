import pandas as pd
from database import engine_source, engine_target

def get_dim_keys(table_name, business_keys, surrogate_key):
    """Helper para obtener las llaves sustitutas (surrogate keys) del Data Warehouse"""
    query = f"SELECT {', '.join(business_keys)}, {surrogate_key} FROM {table_name}"
    return pd.read_sql(query, engine_target)

def load_fact_sales():
    print("Transformando FactSales...")
    # 1. Extracción desde OLTP
    query = """
        SELECT 
            d.ProductID,
            h.CustomerID,
            ISNULL(h.SalesPersonID, -1) AS EmployeeID,
            h.OrderDate,
            h.ShipDate,
            d.SpecialOfferID,
            h.OnlineOrderFlag,
            d.OrderQty AS OrderQuantity,
            d.UnitPrice,
            d.LineTotal AS SalesAmount,
            (d.UnitPrice * d.UnitPriceDiscount * d.OrderQty) AS DiscountAmount
        FROM Sales.SalesOrderHeader h
        INNER JOIN Sales.SalesOrderDetail d ON h.SalesOrderID = d.SalesOrderID;
    """
    df_sales = pd.read_sql(query, engine_source)

    # 2. Transformación de fechas a DateKey (YYYYMMDD)
    df_sales['OrderDateKey'] = pd.to_datetime(df_sales['OrderDate']).dt.strftime('%Y%m%d').astype(int)
    df_sales['ShipDateKey'] = pd.to_datetime(df_sales['ShipDate']).dt.strftime('%Y%m%d').astype(float).astype('Int64')

    # 3. Obtener llaves del DW
    dim_product = get_dim_keys('DimProduct', ['ProductID', 'StandardCost'], 'ProductKey')
    dim_customer = get_dim_keys('DimCustomer', ['CustomerID'], 'CustomerKey')
    dim_employee = get_dim_keys('DimEmployee', ['EmployeeID'], 'EmployeeKey')
    dim_promo = get_dim_keys('DimPromotion', ['SpecialOfferID'], 'PromotionKey')

    # 4. Merges para obtener Surrogate Keys
    df_fact = pd.merge(df_sales, dim_product[['ProductID', 'ProductKey', 'StandardCost']], on='ProductID', how='left')
    df_fact = pd.merge(df_fact, dim_customer, on='CustomerID', how='left')
    df_fact = pd.merge(df_fact, dim_employee, on='EmployeeID', how='left')
    df_fact = pd.merge(df_fact, dim_promo, on='SpecialOfferID', how='left')

    # 5. Cálculos de Costo y Ganancia
    df_fact['TotalCost'] = df_fact['StandardCost'] * df_fact['OrderQuantity']
    df_fact['ProfitAmount'] = df_fact['SalesAmount'] - df_fact['TotalCost']

    # 6. Preparar DataFrame final
    columns_to_keep = [
        'ProductKey', 'CustomerKey', 'EmployeeKey', 'OrderDateKey', 'ShipDateKey', 'PromotionKey',
        'OnlineOrderFlag', 'OrderQuantity', 'UnitPrice', 'SalesAmount', 'DiscountAmount', 'TotalCost', 'ProfitAmount'
    ]
    df_final = df_fact[columns_to_keep]

    # 7. Carga
    df_final.to_sql('FactSales', con=engine_target, if_exists='append', index=False)
    print(f"✅ FactSales cargada: {len(df_final)} registros.")

def load_fact_inventory():
    print("Transformando FactInventory...")
    query = """
        SELECT 
            ProductID,
            ModifiedDate AS Date,
            Quantity
        FROM Production.ProductInventory;
    """
    df_inv = pd.read_sql(query, engine_source)
    df_inv['DateKey'] = pd.to_datetime(df_inv['Date']).dt.strftime('%Y%m%d').astype(int)
    
    dim_product = get_dim_keys('DimProduct', ['ProductID'], 'ProductKey')
    df_fact = pd.merge(df_inv, dim_product, on='ProductID', how='left')
    
    df_final = df_fact[['ProductKey', 'DateKey', 'Quantity']]
    df_final.to_sql('FactInventory', con=engine_target, if_exists='append', index=False)
    print(f"✅ FactInventory cargada: {len(df_final)} registros.")

def load_fact_work_order():
    print("Transformando FactWorkOrder...")
    query = """
        SELECT 
            ProductID,
            StartDate,
            EndDate,
            ScrapReasonID,
            OrderQty,
            ScrappedQty
        FROM Production.WorkOrder;
    """
    df_wo = pd.read_sql(query, engine_source)
    df_wo['StartDateKey'] = pd.to_datetime(df_wo['StartDate']).dt.strftime('%Y%m%d').astype(int)
    df_wo['EndDateKey'] = pd.to_datetime(df_wo['EndDate']).dt.strftime('%Y%m%d').astype(float).astype('Int64')
    
    dim_product = get_dim_keys('DimProduct', ['ProductID'], 'ProductKey')
    dim_scrap = get_dim_keys('DimScrapReason', ['ScrapReasonID'], 'ScrapReasonKey')
    
    df_fact = pd.merge(df_wo, dim_product, on='ProductID', how='left')
    df_fact = pd.merge(df_fact, dim_scrap, on='ScrapReasonID', how='left')
    
    df_final = df_fact[['ProductKey', 'StartDateKey', 'EndDateKey', 'ScrapReasonKey', 'OrderQty', 'ScrappedQty']]
    df_final.to_sql('FactWorkOrder', con=engine_target, if_exists='append', index=False)
    print(f"✅ FactWorkOrder cargada: {len(df_final)} registros.")

def load_fact_bom():
    print("Transformando FactBillOfMaterials...")
    query = """
        SELECT 
            ProductAssemblyID,
            ComponentID,
            StartDate,
            EndDate,
            PerAssemblyQty,
            BOMLevel
        FROM Production.BillOfMaterials;
    """
    df_bom = pd.read_sql(query, engine_source)
    df_bom['StartDateKey'] = pd.to_datetime(df_bom['StartDate']).dt.strftime('%Y%m%d').astype(int)
    df_bom['EndDateKey'] = pd.to_datetime(df_bom['EndDate']).dt.strftime('%Y%m%d').astype(float).astype('Int64')
    
    # Necesitamos ProductKey tanto para el padre como para el hijo
    dim_product = get_dim_keys('DimProduct', ['ProductID'], 'ProductKey')
    
    # Merge Padre (Assembly)
    df_fact = pd.merge(df_bom, dim_product, left_on='ProductAssemblyID', right_on='ProductID', how='left')
    df_fact.rename(columns={'ProductKey': 'ProductAssemblyKey'}, inplace=True)
    df_fact.drop('ProductID', axis=1, inplace=True)
    
    # Merge Hijo (Component)
    df_fact = pd.merge(df_fact, dim_product, left_on='ComponentID', right_on='ProductID', how='left')
    df_fact.rename(columns={'ProductKey': 'ComponentKey'}, inplace=True)
    
    df_final = df_fact[['ProductAssemblyKey', 'ComponentKey', 'StartDateKey', 'EndDateKey', 'PerAssemblyQty', 'BOMLevel']]
    df_final.to_sql('FactBillOfMaterials', con=engine_target, if_exists='append', index=False)
    print(f"✅ FactBillOfMaterials cargada: {len(df_final)} registros.")

if __name__ == "__main__":
    load_fact_sales()
    load_fact_inventory()
    load_fact_work_order()
    load_fact_bom()
