import pandas as pd
from database import engine_source, engine_target

def load_dim_product():
    print("Transformando DimProduct...")
    query = """
        SELECT 
            p.ProductID,
            p.Name AS ProductName,
            ISNULL(ps.Name, 'Sin Subcategoria') AS Subcategory,
            ISNULL(pc.Name, 'Sin Categoria') AS Category,
            p.SafetyStockLevel,
            p.DaysToManufacture,
            p.StandardCost,
            p.ListPrice
        FROM Production.Product p
        LEFT JOIN Production.ProductSubcategory ps ON p.ProductSubcategoryID = ps.ProductSubcategoryID
        LEFT JOIN Production.ProductCategory pc ON ps.ProductCategoryID = pc.ProductCategoryID;
    """
    df = pd.read_sql(query, engine_source)
    df.to_sql('DimProduct', con=engine_target, if_exists='append', index=False)
    print(f"✅ DimProduct cargada: {len(df)} registros.")

def load_dim_employee():
    print("Transformando DimEmployee...")
    query = """
        SELECT 
            e.BusinessEntityID AS EmployeeID,
            CONCAT(p.FirstName, ' ', p.LastName) AS EmployeeName,
            d.Name AS Department,
            ISNULL(sp.SalesQuota, 0) AS SalesQuota
        FROM HumanResources.Employee e
        INNER JOIN Person.Person p ON e.BusinessEntityID = p.BusinessEntityID
        LEFT JOIN HumanResources.EmployeeDepartmentHistory edh ON e.BusinessEntityID = edh.BusinessEntityID AND edh.EndDate IS NULL
        LEFT JOIN HumanResources.Department d ON edh.DepartmentID = d.DepartmentID
        LEFT JOIN Sales.SalesPerson sp ON e.BusinessEntityID = sp.BusinessEntityID;
    """
    df = pd.read_sql(query, engine_source)
    df.to_sql('DimEmployee', con=engine_target, if_exists='append', index=False)
    print(f"✅ DimEmployee cargada: {len(df)} registros.")

def load_dim_date():
    print("Generando DimDate...")
    fechas = pd.date_range(start='2010-01-01', end='2030-12-31')
    df_fechas = pd.DataFrame({'FullDate': fechas})
    df_fechas['DateKey'] = df_fechas['FullDate'].dt.strftime('%Y%m%d').astype(int)
    df_fechas['Day'] = df_fechas['FullDate'].dt.day
    df_fechas['Month'] = df_fechas['FullDate'].dt.month
    df_fechas['Quarter'] = df_fechas['FullDate'].dt.quarter
    df_fechas['Year'] = df_fechas['FullDate'].dt.year
    df_fechas.to_sql('DimDate', con=engine_target, if_exists='append', index=False)
    print(f"✅ DimDate cargada: {len(df_fechas)} registros.")

def load_dim_geography():
    print("Transformando DimGeography...")
    query = """
        SELECT DISTINCT 
            cr.Name AS Country, 
            sp.Name AS State, 
            a.City
        FROM Person.Address a
        INNER JOIN Person.StateProvince sp ON a.StateProvinceID = sp.StateProvinceID
        INNER JOIN Person.CountryRegion cr ON sp.CountryRegionCode = cr.CountryRegionCode;
    """
    df_geo = pd.read_sql(query, engine_source)
    df_geo.to_sql('DimGeography', con=engine_target, if_exists='append', index=False)
    print(f"✅ DimGeography cargada: {len(df_geo)} lugares únicos.")

def load_dim_customer():
    print("Transformando DimCustomer...")
    query_customers = """
        WITH CustomerAddress AS (
            SELECT 
                c.CustomerID,
                c.PersonID,
                ISNULL(CONCAT(p.FirstName, ' ', p.LastName), s.Name) AS CustomerName,
                bea.AddressID,
                ROW_NUMBER() OVER(PARTITION BY c.CustomerID ORDER BY bea.AddressID DESC) as rn
            FROM Sales.Customer c
            LEFT JOIN Person.Person p ON c.PersonID = p.BusinessEntityID
            LEFT JOIN Sales.Store s ON c.StoreID = s.BusinessEntityID
            LEFT JOIN Person.BusinessEntityAddress bea 
                 ON bea.BusinessEntityID = COALESCE(c.PersonID, c.StoreID)
        )
        SELECT 
            ca.CustomerID,
            ca.CustomerName,
            cr.Name AS Country,
            sp.Name AS State,
            a.City,
            pd.YearlyIncome,
            pd.Occupation,
            pd.Education
        FROM CustomerAddress ca
        LEFT JOIN Person.Address a ON ca.AddressID = a.AddressID
        LEFT JOIN Person.StateProvince sp ON a.StateProvinceID = sp.StateProvinceID
        LEFT JOIN Person.CountryRegion cr ON sp.CountryRegionCode = cr.CountryRegionCode
        LEFT JOIN Sales.vPersonDemographics pd ON ca.PersonID = pd.BusinessEntityID
        WHERE ca.rn = 1;
    """
    df_customers = pd.read_sql(query_customers, engine_source)
    df_geo_keys = pd.read_sql("SELECT GeographyKey, Country, State, City FROM DimGeography", engine_target)
    df_merged = pd.merge(df_customers, df_geo_keys, on=['Country', 'State', 'City'], how='left')
    df_final = df_merged[['CustomerID', 'CustomerName', 'GeographyKey', 'YearlyIncome', 'Occupation', 'Education']]
    df_final.to_sql('DimCustomer', con=engine_target, if_exists='append', index=False)
    print(f"✅ DimCustomer cargada: {len(df_final)} clientes con su geografía y demografía.")

def load_dim_promotion():
    print("Transformando DimPromotion...")
    query = """
        SELECT 
            SpecialOfferID,
            Description,
            DiscountPct,
            Type
        FROM Sales.SpecialOffer;
    """
    df = pd.read_sql(query, engine_source)
    df.to_sql('DimPromotion', con=engine_target, if_exists='append', index=False)
    print(f"✅ DimPromotion cargada: {len(df)} promociones.")

def load_dim_scrap_reason():
    print("Transformando DimScrapReason...")
    query = """
        SELECT 
            ScrapReasonID,
            Name
        FROM Production.ScrapReason;
    """
    df = pd.read_sql(query, engine_source)
    df.to_sql('DimScrapReason', con=engine_target, if_exists='append', index=False)
    print(f"✅ DimScrapReason cargada: {len(df)} motivos de merma.")

if __name__ == "__main__":
    load_dim_date()
    load_dim_geography()
    load_dim_product()
    load_dim_employee()
    load_dim_customer()
    load_dim_promotion()
    load_dim_scrap_reason()