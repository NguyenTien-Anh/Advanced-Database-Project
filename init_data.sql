USE supermarket_db;

SET FOREIGN_KEY_CHECKS = 0;

TRUNCATE TABLE ManageProduct;
TRUNCATE TABLE OrderDetail;
TRUNCATE TABLE `Order`;
TRUNCATE TABLE Display;
TRUNCATE TABLE InventoryLot;
TRUNCATE TABLE ProductBatch;
TRUNCATE TABLE Warehouse;
TRUNCATE TABLE Product;
TRUNCATE TABLE Category;
TRUNCATE TABLE Supplier;
TRUNCATE TABLE MemberCard;
TRUNCATE TABLE Customer;
TRUNCATE TABLE EmployeeSalary;
TRUNCATE TABLE Employee;
TRUNCATE TABLE Counter;
TRUNCATE TABLE `Position`;

SET FOREIGN_KEY_CHECKS = 1;

INSERT INTO `Position` (PositionName, BaseSalary, HourlyRate) VALUES
('Thu ngân', 5000000, 25000),
('Bán hàng', 4500000, 20000),
('Quản lý quầy', 8000000, 30000);

INSERT INTO Employee (FullName, PositionID) VALUES
('Nguyen Thi A', 1),
('Tran Van B', 2),
('Le Thi C', 3),
('Pham Van D', 1),
('Hoang Thi E', 2),
('Do Van F', 3),
('Nguyen Thi G', 1),
('Tran Van H', 2),
('Le Thi I', 3),
('Pham Van J', 1);

INSERT INTO Customer (FullName, Phone, Address) VALUES
('Nguyen Van A', '0901111111', 'Hà Nội'),
('Tran Thi B', '0902222222', 'Hải Phòng'),
('Le Van C', '0903333333', 'Đà Nẵng'),
('Pham Thi D', '0904444444', 'TP.HCM'),
('Do Van E', '0905555555', 'Cần Thơ'),
('Nguyen Thi F', '0906666666', 'Huế'),
('Tran Van G', '0907777777', 'Bắc Ninh'),
('Le Thi H', '0908888888', 'Quảng Ninh'),
('Pham Van I', '0909999999', 'Đà Lạt'),
('Hoang Thi J', '0910000000', 'Nha Trang');

INSERT INTO MemberCard (CardNumber, IssueDate, ExpiryDate, CustomerID) VALUES
('CARD001', '2025-08-25', '2026-08-25', 1),
('CARD002', '2025-08-28', '2026-08-28', 2),
('CARD003', '2025-08-29', '2026-08-29', 3),
('CARD004', '2025-09-01', '2026-09-01', 4),
('CARD005', '2025-09-02', '2026-09-02', 5),
('CARD006', '2025-09-03', '2026-09-03', 6),
('CARD007', '2025-09-04', '2026-09-04', 7),
('CARD008', '2025-09-05', '2026-09-05', 8);

INSERT INTO Supplier (SupplierName) VALUES
('Vinamilk'),
('PepsiCo'),
('Acecook'),
('Nestle'),
('Vissan'),
('Kinh Do'),
('TH True Milk'),
('Orion'),
('CocaCola'),
('Bibica');

INSERT INTO Category (CategoryName) VALUES
('Đồ uống'),
('Thực phẩm khô'),
('Rau quả'),
('Bánh kẹo'),
('Sữa'),
('Gia vị'),
('Đồ hộp'),
('Đông lạnh'),
('Cà phê'),
('Nước khoáng');

INSERT INTO Product (ProductName, PurchasePrice, SellingPrice, SupplierID, CategoryID, ShelfLifeDays) VALUES
('Sữa tươi Vinamilk 1L', 20000, 25000, 1, 1, 30),
('Pepsi lon 330ml', 8000, 10000, 2, 1, 180),
('Mì Hảo Hảo tôm chua cay', 3000, 4000, 3, 2, 365),
('Táo Mỹ', 20000, 30000, 2, 3, 7),
('Milo hộp 180ml', 7000, 9000, 4, 1, 180),
('Xúc xích Vissan 200g', 20000, 25000, 5, 8, 180),
('Bánh ChocoPie 12 cái', 25000, 32000, 8, 4, 365),
('Sữa tươi TH 1L', 22000, 28000, 7, 5, 30),
('Muối I-ốt 500g', 5000, 8000, 2, 6, 730),
('Cà phê G7 3in1', 40000, 55000, 4, 9, 365);

INSERT INTO Warehouse (WarehouseName, Location) VALUES
('Kho Hà Nội', 'Hà Nội'),
('Kho Hải Phòng', 'Hải Phòng'),
('Kho Đà Nẵng', 'Đà Nẵng'),
('Kho Cần Thơ', 'Cần Thơ');

INSERT INTO ProductBatch (ProductID, SupplierID, ReceivedDate, UnitCost, QuantityIn) VALUES
(1, 1, '2025-08-20', 20000, 500),
(2, 2, '2025-08-21', 8000, 1000),
(3, 3, '2025-08-22', 3000, 2000),
(4, 2, '2025-08-23', 20000, 300),
(5, 4, '2025-09-05', 7000, 1500),
(6, 5, '2025-09-06', 20000, 600),
(7, 8, '2025-09-07', 25000, 800),
(8, 7, '2025-09-08', 22000, 600),
(9, 2, '2025-09-09', 5000, 1000),
(10, 4, '2025-09-10', 40000, 500);

INSERT INTO InventoryLot (WarehouseID, BatchID, Quantity) VALUES
(1, 1, 500),
(1, 2, 1000),
(2, 3, 2000),
(1, 4, 300),
(2, 5, 800),
(3, 6, 600),
(3, 7, 800),
(4, 8, 600),
(2, 9, 1000),
(3, 10, 500);

INSERT INTO Counter (CounterName, Location, CategoryID) VALUES
('Quầy Đồ uống 1', 'Tầng 1', 1),
('Quầy Thực phẩm 1', 'Tầng 2', 2),
('Quầy Rau quả 1', 'Tầng 1', 3),
('Quầy Bánh kẹo 1', 'Tầng 2', 4),
('Quầy Sữa 1', 'Tầng 1', 5),
('Quầy Gia vị 1', 'Tầng 3', 6),
('Quầy Cà phê 1', 'Tầng 1', 9);

INSERT INTO Display (CounterID, ProductID, MaxDisplayQty, CurrentDisplayQty, RefillThreshold, DisplayPosition) VALUES
(1, 1, 200, 50, 20, 'A1'),
(1, 2, 300, 100, 30, 'A2'),
(2, 3, 400, 150, 40, 'B1'),
(3, 4, 100, 40, 10, 'C1'),
(1, 5, 250, 80, 30, 'A3'),
(4, 7, 200, 70, 20, 'D1'),
(5, 8, 200, 60, 25, 'E1'),
(6, 9, 150, 70, 20, 'F1'),
(7, 10, 180, 90, 30, 'G1');

INSERT INTO `Order` (OrderDate, CustomerID, EmployeeID) VALUES
('2025-08-25 09:00:00', 1, 1),
('2025-08-28 14:30:00', 2, 2),
('2025-09-01 11:15:00', 3, 3),
('2025-09-05 16:45:00', 4, 2),
('2025-09-08 10:20:00', 5, 1),
('2025-09-12 18:00:00', 6, 3),
('2025-09-15 13:10:00', 7, 2),
('2025-09-18 15:00:00', 8, 1),
('2025-09-20 19:20:00', 9, 2),
('2025-09-22 08:30:00', 10, 3);

INSERT INTO OrderDetail (OrderID, ProductID, QuantitySold, UnitPrice) VALUES
(1, 1, 5, 25000),
(1, 2, 10, 10000),
(2, 3, 20, 4000),
(3, 1, 8, 25000),
(3, 2, 5, 10000),
(4, 4, 10, 30000),
(5, 5, 12, 9000),
(6, 6, 6, 25000),
(7, 7, 15, 32000),
(8, 8, 9, 28000),
(9, 9, 20, 8000),
(10, 10, 7, 55000);

INSERT INTO ManageProduct (EmployeeID, ProductID, AssignedDate) VALUES
(1, 1, '2025-08-15'),
(1, 2, '2025-08-15'),
(2, 3, '2025-08-15'),
(3, 4, '2025-08-15'),
(4, 5, '2025-08-18'),
(5, 6, '2025-08-18'),
(6, 7, '2025-08-18'),
(7, 8, '2025-08-19'),
(8, 9, '2025-08-20'),
(9, 10, '2025-08-21');

INSERT INTO EmployeeSalary (SalaryYear, SalaryMonth, EmployeeID, HoursWorked) VALUES
(2025, 8, 1, 140.0),
(2025, 8, 2, 130.0),
(2025, 8, 3, 160.0),
(2025, 8, 4, 150.0),
(2025, 8, 5, 120.0),
(2025, 8, 6, 135.0),
(2025, 9, 1, 160.0),
(2025, 9, 2, 150.0),
(2025, 9, 3, 170.0),
(2025, 9, 4, 155.0),
(2025, 9, 5, 145.0),
(2025, 9, 6, 165.0),
(2025, 9, 7, 150.0),
(2025, 9, 8, 140.0),
(2025, 9, 9, 155.0),
(2025, 9, 10, 145.0);