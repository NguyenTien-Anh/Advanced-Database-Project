SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS supermarket_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE supermarket_db;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS ManageProduct;

DROP TABLE IF EXISTS OrderDetail;

DROP TABLE IF EXISTS `Order`;

DROP TABLE IF EXISTS Display;

DROP TABLE IF EXISTS InventoryLot;

DROP TABLE IF EXISTS ProductBatch;

DROP TABLE IF EXISTS Warehouse;

DROP TABLE IF EXISTS Product;

DROP TABLE IF EXISTS Category;

DROP TABLE IF EXISTS Supplier;

DROP TABLE IF EXISTS MemberCard;

DROP TABLE IF EXISTS Customer;

DROP TABLE IF EXISTS EmployeeSalary;

DROP TABLE IF EXISTS Employee;

DROP TABLE IF EXISTS Counter;

DROP TABLE IF EXISTS `Position`;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE `Position` (
    PositionID INT AUTO_INCREMENT,
    PositionName VARCHAR(100) NOT NULL,
    BaseSalary DECIMAL(10, 2) NOT NULL,
    HourlyRate DECIMAL(10, 2) NOT NULL,
    CONSTRAINT pk_position PRIMARY KEY (PositionID),
    CONSTRAINT uq_position_name UNIQUE (PositionName)
);

CREATE TABLE Employee (
    EmployeeID INT AUTO_INCREMENT,
    FullName VARCHAR(100) NOT NULL,
    PositionID INT NOT NULL,
    CONSTRAINT pk_employee PRIMARY KEY (EmployeeID),
    CONSTRAINT fk_employee_position FOREIGN KEY (PositionID) REFERENCES `Position` (PositionID)
);

CREATE TABLE EmployeeSalary (
    SalaryYear INT NOT NULL,
    SalaryMonth INT NOT NULL,
    EmployeeID INT NOT NULL,
    HoursWorked DECIMAL(6, 2) NOT NULL,
    CONSTRAINT pk_empsalary PRIMARY KEY (
        SalaryYear,
        SalaryMonth,
        EmployeeID
    ),
    CONSTRAINT fk_empsalary_employee FOREIGN KEY (EmployeeID) REFERENCES Employee (EmployeeID)
);

CREATE TABLE Customer (
    CustomerID INT AUTO_INCREMENT,
    FullName VARCHAR(100) NOT NULL,
    Phone VARCHAR(20),
    Address VARCHAR(255),
    CONSTRAINT pk_customer PRIMARY KEY (CustomerID)
);

CREATE TABLE MemberCard (
    CardNumber VARCHAR(20),
    IssueDate DATE NOT NULL,
    ExpiryDate DATE NOT NULL,
    CustomerID INT NOT NULL,
    CONSTRAINT pk_membercard PRIMARY KEY (CardNumber),
    CONSTRAINT fk_membercard_customer FOREIGN KEY (CustomerID) REFERENCES Customer (CustomerID),
    CONSTRAINT uq_membercard_customer UNIQUE (CustomerID)
);

CREATE TABLE Supplier (
    SupplierID INT AUTO_INCREMENT,
    SupplierName VARCHAR(100) NOT NULL,
    CONSTRAINT pk_supplier PRIMARY KEY (SupplierID),
    CONSTRAINT uq_supplier_name UNIQUE (SupplierName)
);

CREATE TABLE Category (
    CategoryID INT AUTO_INCREMENT,
    CategoryName VARCHAR(100) NOT NULL,
    CONSTRAINT pk_category PRIMARY KEY (CategoryID),
    CONSTRAINT uq_category_name UNIQUE (CategoryName)
);

CREATE TABLE Product (
    ProductID INT AUTO_INCREMENT,
    ProductName VARCHAR(200) NOT NULL,
    PurchasePrice DECIMAL(10, 2) NOT NULL,
    SellingPrice DECIMAL(10, 2) NOT NULL,
    SupplierID INT NOT NULL,
    CategoryID INT NOT NULL,
    ShelfLifeDays INT NOT NULL,
    CONSTRAINT pk_product PRIMARY KEY (ProductID),
    CONSTRAINT fk_product_supplier FOREIGN KEY (SupplierID) REFERENCES Supplier (SupplierID),
    CONSTRAINT fk_product_category FOREIGN KEY (CategoryID) REFERENCES Category (CategoryID)
);

CREATE TABLE Warehouse (
    WarehouseID INT AUTO_INCREMENT,
    WarehouseName VARCHAR(100) NOT NULL,
    Location VARCHAR(200) NOT NULL,
    CONSTRAINT pk_warehouse PRIMARY KEY (WarehouseID),
    CONSTRAINT uq_warehouse_name UNIQUE (WarehouseName)
);

CREATE TABLE ProductBatch (
    BatchID BIGINT AUTO_INCREMENT,
    ProductID INT NOT NULL,
    SupplierID INT NOT NULL,
    ReceivedDate DATE NOT NULL,
    UnitCost DECIMAL(10, 2) NOT NULL,
    QuantityIn INT NOT NULL,
    CONSTRAINT pk_productbatch PRIMARY KEY (BatchID),
    CONSTRAINT fk_productbatch_product FOREIGN KEY (ProductID) REFERENCES Product (ProductID),
    CONSTRAINT fk_productbatch_supplier FOREIGN KEY (SupplierID) REFERENCES Supplier (SupplierID)
);

CREATE TABLE InventoryLot (
    WarehouseID INT NOT NULL,
    BatchID BIGINT NOT NULL,
    Quantity INT NOT NULL,
    CONSTRAINT pk_inventorylot PRIMARY KEY (WarehouseID, BatchID),
    CONSTRAINT fk_inventorylot_warehouse FOREIGN KEY (WarehouseID) REFERENCES Warehouse (WarehouseID),
    CONSTRAINT fk_inventorylot_batch FOREIGN KEY (BatchID) REFERENCES ProductBatch (BatchID)
);

CREATE TABLE Counter (
    CounterID INT AUTO_INCREMENT,
    CounterName VARCHAR(100) NOT NULL,
    Location VARCHAR(200) NOT NULL,
    CategoryID INT NOT NULL,
    CONSTRAINT pk_counter PRIMARY KEY (CounterID),
    CONSTRAINT uq_counter_name UNIQUE (CounterName),
    CONSTRAINT fk_counter_category FOREIGN KEY (CategoryID) REFERENCES Category (CategoryID)
);

CREATE TABLE Display (
    CounterID INT NOT NULL,
    ProductID INT NOT NULL,
    MaxDisplayQty INT NOT NULL,
    CurrentDisplayQty INT NOT NULL,
    RefillThreshold INT NOT NULL,
    DisplayPosition VARCHAR(50),
    CONSTRAINT pk_display PRIMARY KEY (CounterID, ProductID),
    CONSTRAINT fk_display_counter FOREIGN KEY (CounterID) REFERENCES Counter (CounterID),
    CONSTRAINT fk_display_product FOREIGN KEY (ProductID) REFERENCES Product (ProductID)
);

CREATE TABLE `Order` (
    OrderID INT AUTO_INCREMENT,
    OrderDate DATETIME NOT NULL,
    CustomerID INT NULL,
    EmployeeID INT NOT NULL,
    CONSTRAINT pk_order PRIMARY KEY (OrderID),
    CONSTRAINT fk_order_customer FOREIGN KEY (CustomerID) REFERENCES Customer (CustomerID),
    CONSTRAINT fk_order_employee FOREIGN KEY (EmployeeID) REFERENCES Employee (EmployeeID)
);

CREATE TABLE OrderDetail (
    OrderID INT NOT NULL,
    ProductID INT NOT NULL,
    QuantitySold INT NOT NULL,
    UnitPrice DECIMAL(10, 2) NOT NULL,
    CONSTRAINT pk_orderdetail PRIMARY KEY (OrderID, ProductID),
    CONSTRAINT fk_orderdetail_order FOREIGN KEY (OrderID) REFERENCES `Order` (OrderID),
    CONSTRAINT fk_orderdetail_product FOREIGN KEY (ProductID) REFERENCES Product (ProductID)
);

CREATE TABLE ManageProduct (
    EmployeeID INT NOT NULL,
    ProductID INT NOT NULL,
    AssignedDate DATETIME NULL,
    CONSTRAINT pk_manageproduct PRIMARY KEY (EmployeeID, ProductID),
    CONSTRAINT fk_manageproduct_employee FOREIGN KEY (EmployeeID) REFERENCES Employee (EmployeeID),
    CONSTRAINT fk_manageproduct_product FOREIGN KEY (ProductID) REFERENCES Product (ProductID)
);

CREATE TABLE SaleFromDisplay (
    OrderID      INT,         -- Mã đơn hàng
    ProductID    INT,         -- Mã sản phẩm
    CounterID    INT,         -- Mã quầy hàng mà sản phẩm được bán từ
    PRIMARY KEY (OrderID, ProductID),  -- Mỗi sản phẩm trong đơn thuộc 1 quầy
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID),
    FOREIGN KEY (ProductID) REFERENCES Product(ProductID),
    FOREIGN KEY (CounterID) REFERENCES Counter(CounterID)
);

CREATE INDEX ix_employee_position ON Employee (PositionID);

CREATE INDEX ix_empsalary_employee ON EmployeeSalary (EmployeeID);

CREATE INDEX ix_membercard_customer ON MemberCard (CustomerID);

CREATE INDEX ix_product_supplier ON Product (SupplierID);

CREATE INDEX ix_product_category ON Product (CategoryID);

CREATE INDEX ix_inventorylot_wh ON InventoryLot (WarehouseID);

CREATE INDEX ix_inventorylot_batch ON InventoryLot (BatchID);

CREATE INDEX ix_counter_category ON Counter (CategoryID);

CREATE INDEX ix_display_counter ON Display (CounterID);

CREATE INDEX ix_display_product ON Display (ProductID);

CREATE INDEX ix_order_customer ON `Order` (CustomerID);

CREATE INDEX ix_order_employee ON `Order` (EmployeeID);

CREATE INDEX ix_orderdetail_product ON OrderDetail (ProductID);