IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'AW_DataWarehouse')
BEGIN
    CREATE DATABASE [AW_DataWarehouse];
END
GO

USE AW_DataWarehouse;
GO

-- 1. DROP TABLES (En orden inverso para evitar errores de llaves foráneas)
IF OBJECT_ID('FactBillOfMaterials', 'U') IS NOT NULL DROP TABLE FactBillOfMaterials;
IF OBJECT_ID('FactInventory', 'U') IS NOT NULL DROP TABLE FactInventory;
IF OBJECT_ID('FactWorkOrder', 'U') IS NOT NULL DROP TABLE FactWorkOrder;
IF OBJECT_ID('FactSales', 'U') IS NOT NULL DROP TABLE FactSales;

IF OBJECT_ID('DimScrapReason', 'U') IS NOT NULL DROP TABLE DimScrapReason;
IF OBJECT_ID('DimPromotion', 'U') IS NOT NULL DROP TABLE DimPromotion;
IF OBJECT_ID('DimCustomer', 'U') IS NOT NULL DROP TABLE DimCustomer;
IF OBJECT_ID('DimEmployee', 'U') IS NOT NULL DROP TABLE DimEmployee;
IF OBJECT_ID('DimProduct', 'U') IS NOT NULL DROP TABLE DimProduct;
IF OBJECT_ID('DimGeography', 'U') IS NOT NULL DROP TABLE DimGeography;
IF OBJECT_ID('DimDate', 'U') IS NOT NULL DROP TABLE DimDate;
GO

-- 2. CREATE DIMENSIONS

-- DimDate
CREATE TABLE DimDate (
    DateKey INT PRIMARY KEY,
    FullDate DATE,
    Day INT,
    Month INT,
    Quarter INT,
    Year INT
);

-- DimGeography
CREATE TABLE DimGeography (
    GeographyKey INT IDENTITY(1,1) PRIMARY KEY,
    Country NVARCHAR(100),
    State NVARCHAR(100),
    City NVARCHAR(100)
);

-- DimProduct
CREATE TABLE DimProduct (
    ProductKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductID INT, 
    ProductName NVARCHAR(100),
    Subcategory NVARCHAR(100),
    Category NVARCHAR(100),
    SafetyStockLevel INT,        
    DaysToManufacture INT,       
    StandardCost DECIMAL(18, 2), 
    ListPrice DECIMAL(18, 2)     
);

-- DimEmployee
CREATE TABLE DimEmployee (
    EmployeeKey INT IDENTITY(1,1) PRIMARY KEY,
    EmployeeID INT, 
    EmployeeName NVARCHAR(100),
    Department NVARCHAR(100),
    SalesQuota DECIMAL(18,2)     
);

-- DimCustomer
CREATE TABLE DimCustomer (
    CustomerKey INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT, 
    CustomerName NVARCHAR(100),
    GeographyKey INT,
    YearlyIncome NVARCHAR(50),   
    Occupation NVARCHAR(50),     
    Education NVARCHAR(50),      
    FOREIGN KEY (GeographyKey) REFERENCES DimGeography(GeographyKey)
);

-- DimPromotion
CREATE TABLE DimPromotion (
    PromotionKey INT IDENTITY(1,1) PRIMARY KEY,
    SpecialOfferID INT,
    Description NVARCHAR(255),
    DiscountPct DECIMAL(10, 4),
    Type NVARCHAR(50)
);

-- DimScrapReason
CREATE TABLE DimScrapReason (
    ScrapReasonKey INT IDENTITY(1,1) PRIMARY KEY,
    ScrapReasonID SMALLINT,
    Name NVARCHAR(50)
);

-- 3. CREATE FACT TABLES

-- FactSales
CREATE TABLE FactSales (
    SalesKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductKey INT,
    CustomerKey INT,
    EmployeeKey INT,
    OrderDateKey INT,            
    ShipDateKey INT,             
    PromotionKey INT,            
    OnlineOrderFlag BIT,         
    OrderQuantity INT,
    UnitPrice DECIMAL(18, 2),
    SalesAmount DECIMAL(18, 2),
    DiscountAmount DECIMAL(18, 2),
    TotalCost DECIMAL(18, 2),
    ProfitAmount DECIMAL(18, 2),
    FOREIGN KEY (ProductKey) REFERENCES DimProduct(ProductKey),
    FOREIGN KEY (CustomerKey) REFERENCES DimCustomer(CustomerKey),
    FOREIGN KEY (EmployeeKey) REFERENCES DimEmployee(EmployeeKey),
    FOREIGN KEY (OrderDateKey) REFERENCES DimDate(DateKey),
    FOREIGN KEY (ShipDateKey) REFERENCES DimDate(DateKey),
    FOREIGN KEY (PromotionKey) REFERENCES DimPromotion(PromotionKey)
);

-- FactWorkOrder
CREATE TABLE FactWorkOrder (
    WorkOrderKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductKey INT,
    StartDateKey INT,
    EndDateKey INT,
    ScrapReasonKey INT NULL,     
    OrderQty INT,
    ScrappedQty INT,
    FOREIGN KEY (ProductKey) REFERENCES DimProduct(ProductKey),
    FOREIGN KEY (StartDateKey) REFERENCES DimDate(DateKey),
    FOREIGN KEY (EndDateKey) REFERENCES DimDate(DateKey),
    FOREIGN KEY (ScrapReasonKey) REFERENCES DimScrapReason(ScrapReasonKey)
);

-- FactInventory
CREATE TABLE FactInventory (
    InventoryKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductKey INT,
    DateKey INT,                 
    Quantity INT,
    FOREIGN KEY (ProductKey) REFERENCES DimProduct(ProductKey),
    FOREIGN KEY (DateKey) REFERENCES DimDate(DateKey)
);

-- FactBillOfMaterials
CREATE TABLE FactBillOfMaterials (
    BOMKey INT IDENTITY(1,1) PRIMARY KEY,
    ProductAssemblyKey INT NULL,  -- El producto padre (Puede ser NULL si es componente raiz)
    ComponentKey INT,             -- El componente hijo
    StartDateKey INT,
    EndDateKey INT NULL,
    PerAssemblyQty DECIMAL(8,2),
    BOMLevel SMALLINT,
    FOREIGN KEY (ProductAssemblyKey) REFERENCES DimProduct(ProductKey),
    FOREIGN KEY (ComponentKey) REFERENCES DimProduct(ProductKey),
    FOREIGN KEY (StartDateKey) REFERENCES DimDate(DateKey),
    FOREIGN KEY (EndDateKey) REFERENCES DimDate(DateKey)
);
GO
