DELIMITER //

-- ========= Drop existing functions and procedures =========
DROP FUNCTION IF EXISTS fn_days_left //
DROP FUNCTION IF EXISTS fn_total_display_qty //
DROP FUNCTION IF EXISTS fn_total_warehouse_qty //
DROP FUNCTION IF EXISTS fn_total_stock //

DROP PROCEDURE IF EXISTS sp_refill_display //
DROP PROCEDURE IF EXISTS sp_create_order //
DROP PROCEDURE IF EXISTS sp_add_order_detail //
DROP PROCEDURE IF EXISTS sp_restock_alerts //
DROP PROCEDURE IF EXISTS sp_list_by_category_sorted_by_display_qty //
DROP PROCEDURE IF EXISTS sp_list_by_counter_sorted_by_display_qty //
DROP PROCEDURE IF EXISTS sp_list_low_on_display_but_has_warehouse //
DROP PROCEDURE IF EXISTS sp_list_out_of_warehouse_but_on_display //
DROP PROCEDURE IF EXISTS sp_list_all_by_total_qty //
DROP PROCEDURE IF EXISTS sp_products_by_revenue_desc //
DROP PROCEDURE IF EXISTS sp_rank_customers_alltime //
DROP PROCEDURE IF EXISTS sp_rank_employees_by_sales //
DROP PROCEDURE IF EXISTS sp_rank_suppliers_by_revenue //
DROP PROCEDURE IF EXISTS sp_find_expired_products //
DROP PROCEDURE IF EXISTS sp_update_near_expiry_prices //
DROP PROCEDURE IF EXISTS sp_display_status //

-- ========= Scalar functions =========
-- tính số ngày còn lại trước khi một lô hàng hết hạn sử dụng.
CREATE FUNCTION fn_days_left(p_BatchID BIGINT, p_AsOf DATE)
RETURNS INT
DETERMINISTIC
BEGIN
  DECLARE v_shelf INT;
  DECLARE v_recv DATE;
  SELECT p.ShelfLifeDays, pb.ReceivedDate
    INTO v_shelf, v_recv
  FROM ProductBatch pb
  JOIN Product p ON p.ProductID = pb.ProductID
  WHERE pb.BatchID = p_BatchID;
  RETURN v_shelf - DATEDIFF(p_AsOf, v_recv);
END//

-- tính tổng số lượng sản phẩm đang có trên tất cả các quầy trưng bày
CREATE FUNCTION fn_total_display_qty(p_ProductID INT)
RETURNS INT
DETERMINISTIC
BEGIN
  DECLARE v_total INT;
  SELECT COALESCE(SUM(CurrentDisplayQty),0) INTO v_total
  FROM Display WHERE ProductID = p_ProductID;
  RETURN v_total;
END//

-- tính tổng số lượng hàng hóa còn lại trong tất cả kho hoặc 1 kho cụ thể
CREATE FUNCTION fn_total_warehouse_qty(p_ProductID INT, p_WarehouseID INT)
RETURNS INT
DETERMINISTIC
BEGIN
  DECLARE v_total INT;
  SELECT COALESCE(SUM(il.Quantity),0) INTO v_total
  FROM InventoryLot il
  JOIN ProductBatch pb ON pb.BatchID = il.BatchID
  WHERE pb.ProductID = p_ProductID
    AND (p_WarehouseID IS NULL OR il.WarehouseID = p_WarehouseID);
  RETURN v_total;
END//

-- tính tổng số lượng hiện có của 1 sản phẩm
CREATE FUNCTION fn_total_stock(p_ProductID INT)
RETURNS INT
DETERMINISTIC
BEGIN
  RETURN fn_total_display_qty(p_ProductID) + fn_total_warehouse_qty(p_ProductID, NULL);
END//

-- ========= Nghiệp vụ nhập quầy từ kho (FEFO, kiểm chủng loại & trần quầy) =========
CREATE PROCEDURE sp_refill_display(
    IN p_ProductID INT,
    IN p_CounterID INT,
    IN p_WarehouseID INT,
    IN p_Quantity INT
)
BEGIN
    DECLARE stock INT DEFAULT 0;
    DECLARE remain INT;
    DECLARE b_id BIGINT;
    DECLARE b_qty INT;

    DECLARE v_counter_cat INT;
    DECLARE v_product_cat INT;

    DECLARE v_max INT;
    DECLARE v_cur INT;

    -- Kiểm số lượng nhập
    IF p_Quantity <= 0 THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Refill quantity must be positive';
    END IF;

    -- Kiểm chủng loại quầy == chủng loại sản phẩm
    SELECT CategoryID INTO v_counter_cat FROM Counter WHERE CounterID = p_CounterID;
    SELECT CategoryID INTO v_product_cat FROM Product WHERE ProductID = p_ProductID;
    IF v_counter_cat IS NULL OR v_product_cat IS NULL OR v_counter_cat <> v_product_cat THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product category not allowed on this counter';
    END IF;

    -- Kiểm không vượt MaxDisplayQty
    SELECT MaxDisplayQty, CurrentDisplayQty
      INTO v_max, v_cur
    FROM Display
    WHERE CounterID = p_CounterID AND ProductID = p_ProductID
    FOR UPDATE;
    IF v_max IS NULL THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'No placement defined (MaxDisplayQty) for product on this counter';
    END IF;
    IF v_cur + p_Quantity > v_max THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Exceeding MaxDisplayQty on counter';
    END IF;

    -- Kiểm tồn kho
    SELECT COALESCE(SUM(il.Quantity),0)
      INTO stock
    FROM InventoryLot il
    JOIN ProductBatch pb ON il.BatchID = pb.BatchID
    WHERE il.WarehouseID = p_WarehouseID AND pb.ProductID = p_ProductID;

    IF stock < p_Quantity THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Not enough stock in warehouse to refill';
    END IF;

    -- Trừ kho theo FEFO (batch cũ trước)
    SET remain = p_Quantity;
    WHILE remain > 0 DO
      SELECT il.BatchID, il.Quantity
        INTO b_id, b_qty
      FROM InventoryLot il
      JOIN ProductBatch pb ON il.BatchID = pb.BatchID
      WHERE il.WarehouseID = p_WarehouseID
        AND pb.ProductID = p_ProductID
        AND il.Quantity > 0
      ORDER BY pb.ReceivedDate ASC
      LIMIT 1;

      IF b_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Inconsistent inventory while refilling';
      END IF;

      IF b_qty >= remain THEN
        UPDATE InventoryLot
           SET Quantity = Quantity - remain
         WHERE WarehouseID = p_WarehouseID AND BatchID = b_id;
        SET remain = 0;
      ELSE
        UPDATE InventoryLot
           SET Quantity = 0
         WHERE WarehouseID = p_WarehouseID AND BatchID = b_id;
        SET remain = remain - b_qty;
      END IF;
    END WHILE;

    -- Cộng lên quầy
    UPDATE Display
       SET CurrentDisplayQty = CurrentDisplayQty + p_Quantity
     WHERE CounterID = p_CounterID AND ProductID = p_ProductID;
END//

-- ========= Bán hàng: tạo order + thêm dòng chi tiết (trừ tồn quầy, không vượt quầy) =========
CREATE PROCEDURE sp_create_order(
    IN p_OrderDate DATETIME,
    IN p_CustomerID INT,
    IN p_EmployeeID INT,
    OUT p_OrderID INT
)
BEGIN
  INSERT INTO `Order`(OrderDate, CustomerID, EmployeeID)
  VALUES(p_OrderDate, p_CustomerID, p_EmployeeID);
  SET p_OrderID = LAST_INSERT_ID();
END//

CREATE PROCEDURE sp_add_order_detail(
    IN p_OrderID INT,
    IN p_ProductID INT,
    IN p_CounterID INT,
    IN p_Quantity INT
)
BEGIN
  DECLARE v_price DECIMAL(10,2);
  DECLARE v_cur INT;

  IF p_Quantity <= 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantity must be positive';
  END IF;

  SELECT SellingPrice INTO v_price FROM Product WHERE ProductID = p_ProductID;
  IF v_price IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product not found';
  END IF;

  -- Kiểm tồn quầy tại đúng quầy bán
  SELECT CurrentDisplayQty
    INTO v_cur
  FROM Display
  WHERE CounterID = p_CounterID AND ProductID = p_ProductID
  FOR UPDATE;

  IF v_cur IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product not displayed on this counter';
  END IF;
  IF v_cur < p_Quantity THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Not enough quantity on display';
  END IF;

  -- Trừ tồn quầy
  UPDATE Display
     SET CurrentDisplayQty = CurrentDisplayQty - p_Quantity
   WHERE CounterID = p_CounterID AND ProductID = p_ProductID;

  -- Ghi chi tiết đơn
  INSERT INTO OrderDetail(OrderID, ProductID, QuantitySold, UnitPrice)
  VALUES(p_OrderID, p_ProductID, p_Quantity, v_price);
END//

-- ========= Cảnh báo & liệt kê theo yêu cầu =========
CREATE PROCEDURE sp_restock_alerts()
BEGIN
  SELECT d.CounterID, c.CounterName, d.ProductID, p.ProductName,
         d.CurrentDisplayQty, d.RefillThreshold, d.MaxDisplayQty
  FROM Display d
  JOIN Counter c ON c.CounterID = d.CounterID
  JOIN Product p ON p.ProductID = d.ProductID
  WHERE d.CurrentDisplayQty < d.RefillThreshold
  ORDER BY d.CurrentDisplayQty ASC;
END//

CREATE PROCEDURE sp_list_by_category_sorted_by_display_qty(IN p_CategoryID INT)
BEGIN
  SELECT 
        d.CounterID, 
        p.ProductID, 
        p.ProductName,
        c.CategoryName,  -- THÊM TÊN CATEGORY
        fn_total_display_qty(p.ProductID) as OnDisplay,
        p.SellingPrice,
        -- THÊM TỒN KHO: Sử dụng hàm để lấy tổng tồn kho từ tất cả các kho
        fn_total_stock(p.ProductID) AS TotalQty,
        fn_total_warehouse_qty(p.ProductID, NULL) AS InWarehouse 
  FROM 
        Display d
  JOIN 
        Product p ON p.ProductID = d.ProductID
  JOIN 
        Category c ON c.CategoryID = p.CategoryID -- JOIN BẢNG CATEGORY
  WHERE 
        p.CategoryID = p_CategoryID
  ORDER BY 
        d.CurrentDisplayQty ASC;
END//

-- lấy danh sách các sản phẩm đang được trưng bày tại một quầy hàng, sắp xếp kết quả theo số lượng trưng bày hiện tại
CREATE PROCEDURE sp_list_by_counter_sorted_by_display_qty(IN p_CounterID INT)
BEGIN
  SELECT 
        d.CounterID, 
        p.ProductID, 
        p.ProductName,
        c.CategoryName,
        fn_total_display_qty(p.ProductID) as OnDisplay,
        p.SellingPrice,
        fn_total_stock(p.ProductID) AS TotalQty,
        fn_total_warehouse_qty(p.ProductID, NULL) AS InWarehouse 
  FROM 
        Display d
  JOIN 
        Product p ON p.ProductID = d.ProductID
  JOIN 
        Counter counter ON counter.CounterID = d.CounterID
  JOIN 
        Category c ON c.CategoryID = p.CategoryID
  WHERE 
        d.CounterID = p_CounterID
  ORDER BY 
        d.CurrentDisplayQty ASC;
END//

-- liệt kê những sản phẩm đang có số lượng trưng bày thấp hơn ngưỡng cần bổ sung nhưng vẫn còn hàng trong kho
CREATE PROCEDURE sp_list_low_on_display_but_has_warehouse()
BEGIN
  SELECT 
        d.CounterID, 
        c.CounterName,
        d.ProductID, 
        p.ProductName,
        d.CurrentDisplayQty, 
        d.RefillThreshold,
        fn_total_warehouse_qty(d.ProductID, NULL) AS WarehouseQty
  FROM 
        Display d
  JOIN 
        Product p ON p.ProductID = d.ProductID
  JOIN 
        Counter c ON c.CounterID = d.CounterID
  WHERE 
        d.CurrentDisplayQty < d.RefillThreshold
    AND 
        fn_total_warehouse_qty(d.ProductID, NULL) > 0
  ORDER BY 
        d.CurrentDisplayQty ASC;
END//

-- Liệt kê những sản phẩm đang được trưng bày nhưng đã hết sạch hàng trong kho
CREATE PROCEDURE sp_list_out_of_warehouse_but_on_display()
BEGIN
  SELECT d.CounterID, d.ProductID, p.ProductName,
         d.CurrentDisplayQty
  FROM Display d
  JOIN Product p ON p.ProductID = d.ProductID
  WHERE fn_total_warehouse_qty(d.ProductID, NULL) = 0
    AND d.CurrentDisplayQty > 0;
END//

-- liệt kê toàn bộ sản phẩm, sắp xếp theo tổng số lượng tồn kho ít nhất
CREATE PROCEDURE sp_list_all_by_total_qty()
BEGIN
    SELECT 
        p.ProductID, 
        p.ProductName,
        c.CategoryID,
        c.CategoryName,
        fn_total_display_qty(p.ProductID) AS OnDisplay,
        fn_total_warehouse_qty(p.ProductID, NULL) AS InWarehouse,
        fn_total_stock(p.ProductID) AS TotalQty,
        p.SellingPrice
    FROM 
        Product p
    JOIN 
        Category c ON p.CategoryID = c.CategoryID
    ORDER BY 
        TotalQty ASC, p.ProductID ASC;
END//

-- lập báo cáo doanh thu theo từng sản phẩm trong một tháng và năm, sắp xếp theo doanh thu giảm dần.
CREATE PROCEDURE sp_products_by_revenue_desc(IN p_Year INT, IN p_Month INT)
BEGIN
  SELECT od.ProductID, p.ProductName,
         SUM(od.QuantitySold*od.UnitPrice) AS Revenue
  FROM OrderDetail od
  JOIN `Order` o ON o.OrderID = od.OrderID
  JOIN Product p ON p.ProductID = od.ProductID
  WHERE YEAR(o.OrderDate) = p_Year AND MONTH(o.OrderDate) = p_Month
  GROUP BY od.ProductID, p.ProductName
  ORDER BY Revenue DESC, od.ProductID ASC;
END//

-- tổng số tiền mỗi khách hàng chi từ trước đến nay
CREATE PROCEDURE sp_rank_customers_alltime()
BEGIN
  SELECT c.CustomerID, c.FullName,
         COALESCE(SUM(od.QuantitySold*od.UnitPrice),0) AS TotalSpent
  FROM Customer c
  LEFT JOIN `Order` o ON o.CustomerID = c.CustomerID
  LEFT JOIN OrderDetail od ON od.OrderID = o.OrderID
  GROUP BY c.CustomerID, c.FullName
  ORDER BY TotalSpent DESC, c.CustomerID ASC;
END//

-- Tổng doanh số của mỗi nhân viên trong một tháng và năm
CREATE PROCEDURE sp_rank_employees_by_sales(IN p_Year INT, IN p_Month INT)
BEGIN
  SELECT e.EmployeeID,
         SUM(od.QuantitySold*od.UnitPrice) AS SalesAmount
  FROM `Order` o
  JOIN OrderDetail od ON od.OrderID = o.OrderID
  JOIN Employee e ON e.EmployeeID = o.EmployeeID
  WHERE YEAR(o.OrderDate) = p_Year AND MONTH(o.OrderDate) = p_Month
  GROUP BY e.EmployeeID
  ORDER BY SalesAmount DESC, e.EmployeeID ASC;
END//

-- Xếp hạng nhà cung cấp theo doanh thu trong một tháng và năm
CREATE PROCEDURE sp_rank_suppliers_by_revenue(IN p_Year INT, IN p_Month INT)
BEGIN
  SELECT s.SupplierID, s.SupplierName,
         SUM(od.QuantitySold*od.UnitPrice) AS Revenue
  FROM OrderDetail od
  JOIN Product p ON p.ProductID = od.ProductID
  JOIN Supplier s ON s.SupplierID = p.SupplierID
  JOIN `Order` o ON o.OrderID = od.OrderID
  WHERE YEAR(o.OrderDate) = p_Year AND MONTH(o.OrderDate) = p_Month
  GROUP BY s.SupplierID, s.SupplierName
  ORDER BY Revenue DESC, s.SupplierID ASC;
END//

-- ========= Hàng quá hạn bán & giảm giá gần hết hạn =========
CREATE PROCEDURE sp_find_expired_products(IN p_ThresholdDays INT, IN p_AsOf DATE)
BEGIN
  SELECT pb.BatchID, p.ProductID, p.ProductName,
         pb.ReceivedDate,
         pb.ReceivedDate + INTERVAL p.ShelfLifeDays DAY AS ExpiryDate,
         DATEDIFF(p_AsOf, pb.ReceivedDate) - p.ShelfLifeDays AS OverDays,
         p.ShelfLifeDays - DATEDIFF(p_AsOf, pb.ReceivedDate) AS DaysLeft
  FROM ProductBatch pb
  JOIN Product p ON p.ProductID = pb.ProductID
  HAVING DaysLeft <= p_ThresholdDays AND DaysLeft > -30
  ORDER BY DaysLeft ASC, pb.BatchID ASC;
END//

CREATE PROCEDURE sp_update_near_expiry_prices()
BEGIN
  DECLARE d DATE;
  SET d = CURDATE();

  UPDATE Product p
  JOIN Category c ON c.CategoryID = p.CategoryID
  JOIN ProductBatch pb ON pb.ProductID = p.ProductID
  SET p.SellingPrice = p.SellingPrice * 0.5
  WHERE c.CategoryName = 'Thực phẩm khô'
    AND DATEDIFF(pb.ReceivedDate + INTERVAL p.ShelfLifeDays DAY, d) < 5;

  UPDATE Product p
  JOIN Category c ON c.CategoryID = p.CategoryID
  JOIN ProductBatch pb ON pb.ProductID = p.ProductID
  SET p.SellingPrice = p.SellingPrice * 0.5
  WHERE c.CategoryName = 'Rau quả'
    AND DATEDIFF(pb.ReceivedDate + INTERVAL p.ShelfLifeDays DAY, d) < 1;
END//

-- ========= Cảnh báo thiếu hàng trên quầy =========
CREATE PROCEDURE sp_display_status()
BEGIN
    SELECT 
        d.CounterID, 
        c.CounterName, 
        d.ProductID, 
        p.ProductName,
        d.CurrentDisplayQty, 
        d.RefillThreshold,
        fn_total_warehouse_qty(d.ProductID, NULL) AS TotalWarehouseQty,
        w.WarehouseID,
        w.WarehouseName,
        il.Quantity AS WarehouseQty,
        'LOW' AS Status
    FROM 
        Display d
    JOIN 
        Counter c ON c.CounterID = d.CounterID
    JOIN 
        Product p ON p.ProductID = d.ProductID
    JOIN
        ProductBatch pb ON pb.ProductID = d.ProductID
    JOIN 
        InventoryLot il ON il.BatchID = pb.BatchID
    JOIN
        Warehouse w ON w.WarehouseID = il.WarehouseID
    WHERE 
        d.CurrentDisplayQty < d.RefillThreshold  -- Chỉ lấy các mặt hàng SẮP HẾT
    ORDER BY 
        d.CounterID, d.ProductID, w.WarehouseName; -- Quan trọng: Sắp xếp để Python dễ dàng gom nhóm
END//
DELIMITER ;