/* ================================
   CREATE DATABASE
================================ */
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'CarShowroom')
    CREATE DATABASE CarShowroom;
GO

USE CarShowroom;
GO

/* ================================
   TABLES
================================ */
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Brand')
CREATE TABLE Brand (
    BrandID VARCHAR(50) PRIMARY KEY,
    BrandName NVARCHAR(100) NOT NULL
);
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Model')
CREATE TABLE Model (
    ModelID VARCHAR(50) PRIMARY KEY,
    BrandID VARCHAR(50) NOT NULL,
    ModelName NVARCHAR(100) NOT NULL,
    Year INT,
    FOREIGN KEY (BrandID) REFERENCES Brand(BrandID)
);
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Car')
CREATE TABLE Car (
    CarID VARCHAR(50) PRIMARY KEY,
    ModelID VARCHAR(50) NOT NULL,
    Color NVARCHAR(50),
    Price DECIMAL(18,0) NOT NULL,
    Mileage INT,
    Gearbox NVARCHAR(20),
    FuelType NVARCHAR(20),
    Status NVARCHAR(20) DEFAULT N'موجود',
    Description NVARCHAR(MAX),
    FOREIGN KEY (ModelID) REFERENCES Model(ModelID)
);
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Customer')
CREATE TABLE Customer (
    CustomerID VARCHAR(50) PRIMARY KEY,
    FullName NVARCHAR(150),
    Phone NVARCHAR(20),
    NationalCode CHAR(10),
    Address NVARCHAR(300)
);
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Employee')
CREATE TABLE Employee (
    EmployeeID VARCHAR(50) PRIMARY KEY,
    FullName NVARCHAR(150),
    Phone NVARCHAR(20),
    Position NVARCHAR(50)
);
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Sale')
CREATE TABLE Sale (
    SaleID VARCHAR(50) PRIMARY KEY,
    CarID VARCHAR(50),
    CustomerID VARCHAR(50),
    EmployeeID VARCHAR(50),
    SaleDate DATE,
    FinalPrice DECIMAL(18,0),
    PaymentMethod NVARCHAR(50),
    Notes NVARCHAR(MAX),
    FOREIGN KEY (CarID) REFERENCES Car(CarID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(CustomerID),
    FOREIGN KEY (EmployeeID) REFERENCES Employee(EmployeeID)
);
GO

/* ================================
   STORED PROCEDURES - BRAND
================================ */
CREATE OR ALTER PROCEDURE InsertBrand
@BrandID VARCHAR(50),
@BrandName NVARCHAR(100)
AS
INSERT INTO Brand VALUES (@BrandID, @BrandName);
GO

CREATE OR ALTER PROCEDURE UpdateBrand
@BrandID VARCHAR(50),
@BrandName NVARCHAR(100)
AS
UPDATE Brand SET BrandName=@BrandName WHERE BrandID=@BrandID;
GO

CREATE OR ALTER PROCEDURE DeleteBrand
@BrandID VARCHAR(50)
AS
DELETE FROM Brand WHERE BrandID=@BrandID;
GO

CREATE OR ALTER PROCEDURE GetBrandList
AS
SELECT BrandID, BrandName FROM Brand ORDER BY BrandName;
GO

/* ================================
   STORED PROCEDURES - MODEL
================================ */
CREATE OR ALTER PROCEDURE InsertModel
@ModelID VARCHAR(50),
@BrandID VARCHAR(50),
@ModelName NVARCHAR(100),
@Year INT
AS
INSERT INTO Model VALUES (@ModelID, @BrandID, @ModelName, @Year);
GO

CREATE OR ALTER PROCEDURE UpdateModel
@ModelID VARCHAR(50),
@BrandID VARCHAR(50),
@ModelName NVARCHAR(100),
@Year INT
AS
UPDATE Model
SET BrandID=@BrandID, ModelName=@ModelName, Year=@Year
WHERE ModelID=@ModelID;
GO

CREATE OR ALTER PROCEDURE DeleteModel
@ModelID VARCHAR(50)
AS
DELETE FROM Model WHERE ModelID=@ModelID;
GO

CREATE OR ALTER PROCEDURE GetModelList
AS
SELECT m.ModelID, m.ModelName, m.Year, b.BrandName
FROM Model m
JOIN Brand b ON m.BrandID=b.BrandID
ORDER BY b.BrandName, m.ModelName;
GO

/* ================================
   STORED PROCEDURES - CAR
================================ */
CREATE OR ALTER PROCEDURE InsertCar
@CarID VARCHAR(50),
@ModelID VARCHAR(50),
@Color NVARCHAR(50),
@Price DECIMAL(18,0),
@Mileage INT,
@Gearbox NVARCHAR(20),
@FuelType NVARCHAR(20),
@Status NVARCHAR(20),
@Description NVARCHAR(MAX)
AS
INSERT INTO Car
VALUES (@CarID,@ModelID,@Color,@Price,@Mileage,@Gearbox,@FuelType,@Status,@Description);
GO

CREATE OR ALTER PROCEDURE UpdateCar
@CarID VARCHAR(50),
@ModelID VARCHAR(50),
@Color NVARCHAR(50),
@Price DECIMAL(18,0),
@Mileage INT,
@Gearbox NVARCHAR(20),
@FuelType NVARCHAR(20),
@Status NVARCHAR(20),
@Description NVARCHAR(MAX)
AS
UPDATE Car
SET ModelID=@ModelID, Color=@Color, Price=@Price, Mileage=@Mileage,
    Gearbox=@Gearbox, FuelType=@FuelType, Status=@Status, Description=@Description
WHERE CarID=@CarID;
GO

CREATE OR ALTER PROCEDURE DeleteCar
@CarID VARCHAR(50)
AS
DELETE FROM Car WHERE CarID=@CarID;
GO

CREATE OR ALTER PROCEDURE GetCarList
AS
SELECT
    c.CarID,
    b.BrandName + ' ' + m.ModelName + ' ' + CAST(m.Year AS VARCHAR) AS FullName,
    c.Color, c.Price, c.Mileage, c.Status, c.Gearbox, c.FuelType, c.Description
FROM Car c
JOIN Model m ON c.ModelID=m.ModelID
JOIN Brand b ON m.BrandID=b.BrandID;
GO

/* ================================
   STORED PROCEDURES - CUSTOMER
================================ */
CREATE OR ALTER PROCEDURE InsertCustomer
@CustomerID VARCHAR(50),
@FullName NVARCHAR(150),
@Phone NVARCHAR(20),
@NationalCode CHAR(10),
@Address NVARCHAR(300)
AS
INSERT INTO Customer VALUES (@CustomerID,@FullName,@Phone,@NationalCode,@Address);
GO

CREATE OR ALTER PROCEDURE UpdateCustomer
@CustomerID VARCHAR(50),
@FullName NVARCHAR(150),
@Phone NVARCHAR(20),
@NationalCode CHAR(10),
@Address NVARCHAR(300)
AS
UPDATE Customer
SET FullName=@FullName, Phone=@Phone, NationalCode=@NationalCode, Address=@Address
WHERE CustomerID=@CustomerID;
GO

CREATE OR ALTER PROCEDURE DeleteCustomer
@CustomerID VARCHAR(50)
AS
DELETE FROM Customer WHERE CustomerID=@CustomerID;
GO

CREATE OR ALTER PROCEDURE GetCustomerList
AS
SELECT CustomerID, FullName, Phone, NationalCode, Address
FROM Customer ORDER BY FullName;
GO

/* ================================
   STORED PROCEDURES - EMPLOYEE
================================ */
CREATE OR ALTER PROCEDURE InsertEmployee
@EmployeeID VARCHAR(50),
@FullName NVARCHAR(150),
@Phone NVARCHAR(20),
@Position NVARCHAR(50)
AS
INSERT INTO Employee VALUES (@EmployeeID,@FullName,@Phone,@Position);
GO

CREATE OR ALTER PROCEDURE UpdateEmployee
@EmployeeID VARCHAR(50),
@FullName NVARCHAR(150),
@Phone NVARCHAR(20),
@Position NVARCHAR(50)
AS
UPDATE Employee
SET FullName=@FullName, Phone=@Phone, Position=@Position
WHERE EmployeeID=@EmployeeID;
GO

CREATE OR ALTER PROCEDURE DeleteEmployee
@EmployeeID VARCHAR(50)
AS
DELETE FROM Employee WHERE EmployeeID=@EmployeeID;
GO

CREATE OR ALTER PROCEDURE GetEmployeeList
AS
SELECT EmployeeID, FullName, Phone, Position
FROM Employee ORDER BY FullName;
GO

/* ================================
   STORED PROCEDURES - SALE
================================ */
CREATE OR ALTER PROCEDURE InsertSale
@SaleID VARCHAR(50),
@CarID VARCHAR(50),
@CustomerID VARCHAR(50),
@EmployeeID VARCHAR(50),
@SaleDate DATE,
@FinalPrice DECIMAL(18,0),
@PaymentMethod NVARCHAR(50),
@Notes NVARCHAR(MAX)
AS
BEGIN
    INSERT INTO Sale VALUES
    (@SaleID,@CarID,@CustomerID,@EmployeeID,@SaleDate,@FinalPrice,@PaymentMethod,@Notes);

    UPDATE Car SET Status=N'فروخته شده' WHERE CarID=@CarID;
END;
GO

CREATE OR ALTER PROCEDURE GetSaleList
AS
SELECT
    s.SaleID,
    s.SaleDate,
    s.FinalPrice,
    c.FullName AS CustomerName,
    e.FullName AS EmployeeName,
    b.BrandName + ' ' + m.ModelName + ' ' + CAST(m.Year AS VARCHAR) AS CarFullName
FROM Sale s
JOIN Customer c ON s.CustomerID=c.CustomerID
JOIN Employee e ON s.EmployeeID=e.EmployeeID
JOIN Car carTbl ON s.CarID=carTbl.CarID
JOIN Model m ON carTbl.ModelID=m.ModelID
JOIN Brand b ON m.BrandID=b.BrandID
ORDER BY s.SaleDate DESC;
GO
