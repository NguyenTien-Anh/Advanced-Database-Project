-- =========================================
-- Supermarket DB - TRIGGERS & PROCEDURES (FINAL FIX)
-- MySQL 8.0+
-- =========================================

-- Định nghĩa DELIMITER một lần ở đầu file
DELIMITER // 

/* ==========================================================
   1) PRODUCT: giá bán phải > giá nhập 
   ========================================================== */

-- Trigger cho BEFORE INSERT
DROP TRIGGER IF EXISTS trg_product_price_bi //
CREATE TRIGGER trg_product_price_bi
BEFORE INSERT ON Product
FOR EACH ROW
BEGIN
  IF NEW.SellingPrice <= NEW.PurchasePrice THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'SellingPrice must be greater than PurchasePrice';
  END IF;
END //

-- Trigger cho BEFORE UPDATE
DROP TRIGGER IF EXISTS trg_product_price_bu //
CREATE TRIGGER trg_product_price_bu
BEFORE UPDATE ON Product
FOR EACH ROW
BEGIN
  IF NEW.SellingPrice <= NEW.PurchasePrice THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'SellingPrice must be greater than PurchasePrice';
  END IF;
END //


/* ==========================================================
   2) DISPLAY: số lượng hợp lệ + đúng chủng loại
   ========================================================== */

-- Trigger: Kiểm tra chủng loại (BEFORE INSERT)
DROP TRIGGER IF EXISTS trg_display_same_category_bi //
CREATE TRIGGER trg_display_same_category_bi
BEFORE INSERT ON Display
FOR EACH ROW
BEGIN
  DECLARE v_prod_cat INT;
  DECLARE v_counter_cat INT;

  SELECT CategoryID INTO v_prod_cat
  FROM Product WHERE ProductID = NEW.ProductID;

  SELECT CategoryID INTO v_counter_cat
  FROM Counter WHERE CounterID = NEW.CounterID;

  IF v_prod_cat IS NULL OR v_counter_cat IS NULL OR v_prod_cat <> v_counter_cat THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Product category must match Counter category';
  END IF;
END //

-- Trigger: Kiểm tra chủng loại (BEFORE UPDATE)
DROP TRIGGER IF EXISTS trg_display_same_category_bu //
CREATE TRIGGER trg_display_same_category_bu
BEFORE UPDATE ON Display
FOR EACH ROW
BEGIN
  DECLARE v_prod_cat INT;
  DECLARE v_counter_cat INT;

  SELECT CategoryID INTO v_prod_cat
  FROM Product WHERE ProductID = NEW.ProductID;

  SELECT CategoryID INTO v_counter_cat
  FROM Counter WHERE CounterID = NEW.CounterID;

  IF v_prod_cat IS NULL OR v_counter_cat IS NULL OR v_prod_cat <> v_counter_cat THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Product category must match Counter category';
  END IF;
END //

-- Trigger: Kiểm tra giới hạn số lượng (BEFORE INSERT)
DROP TRIGGER IF EXISTS trg_display_qty_bounds_bi //
CREATE TRIGGER trg_display_qty_bounds_bi
BEFORE INSERT ON Display
FOR EACH ROW
BEGIN
  IF NEW.MaxDisplayQty < 0 OR NEW.CurrentDisplayQty < 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantities must be non-negative';
  END IF;

  IF NEW.CurrentDisplayQty > NEW.MaxDisplayQty THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'CurrentDisplayQty cannot exceed MaxDisplayQty';
  END IF;

  IF NEW.RefillThreshold < 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RefillThreshold must be non-negative';
  END IF;
END //

-- Trigger: Kiểm tra giới hạn số lượng (BEFORE UPDATE)
DROP TRIGGER IF EXISTS trg_display_qty_bounds_bu //
CREATE TRIGGER trg_display_qty_bounds_bu
BEFORE UPDATE ON Display
FOR EACH ROW
BEGIN
  IF NEW.MaxDisplayQty < 0 OR NEW.CurrentDisplayQty < 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantities must be non-negative';
  END IF;

  IF NEW.CurrentDisplayQty > NEW.MaxDisplayQty THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'CurrentDisplayQty cannot exceed MaxDisplayQty';
  END IF;

  IF NEW.RefillThreshold < 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'RefillThreshold must be non-negative';
  END IF;
END //


/* ==========================================================
   3) ORDERDETAIL: số lượng/đơn giá dương + không bán vượt quầy 
   ========================================================== */

-- Trigger: Kiểm tra bán vượt quầy (BEFORE INSERT)
DROP TRIGGER IF EXISTS trg_orderdetail_no_over_sell_bi //
CREATE TRIGGER trg_orderdetail_no_over_sell_bi
BEFORE INSERT ON OrderDetail
FOR EACH ROW
BEGIN
  DECLARE v_counter INT;
  DECLARE v_on_counter INT;
  DECLARE v_other_in_order INT;

  -- Tìm quầy tương ứng dòng bán này
  SELECT CounterID INTO v_counter
  FROM SaleFromDisplay
  WHERE OrderID = NEW.OrderID AND ProductID = NEW.ProductID;

  IF v_counter IS NULL THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Missing SaleFromDisplay mapping (Order, Product → Counter)';
  END IF;

  -- Số đang có trên quầy đó
  SELECT CurrentDisplayQty INTO v_on_counter
  FROM Display
  WHERE CounterID = v_counter AND ProductID = NEW.ProductID
  FOR UPDATE;

  IF v_on_counter IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product not displayed on selected counter';
  END IF;

  -- Tổng đã ghi cho sản phẩm này trong cùng đơn 
  SELECT COALESCE(SUM(QuantitySold), 0) INTO v_other_in_order
  FROM OrderDetail
  WHERE OrderID = NEW.OrderID AND ProductID = NEW.ProductID;

  IF (NEW.QuantitySold + v_other_in_order) > v_on_counter THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Selling quantity exceeds current quantity on the counter';
  END IF;

  -- Kiểm tra UnitPrice > PurchasePrice
  IF NEW.UnitPrice <= (SELECT PurchasePrice FROM Product WHERE ProductID = NEW.ProductID) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'UnitPrice must be greater than Product.PurchasePrice';
  END IF;
END //

-- Trigger: Kiểm tra bán vượt quầy (BEFORE UPDATE)
DROP TRIGGER IF EXISTS trg_orderdetail_no_over_sell_bu //
CREATE TRIGGER trg_orderdetail_no_over_sell_bu
BEFORE UPDATE ON OrderDetail
FOR EACH ROW
BEGIN
  DECLARE v_counter INT;
  DECLARE v_on_counter INT;
  DECLARE v_other_in_order INT;

  -- Tìm quầy tương ứng dòng bán này
  SELECT CounterID INTO v_counter
  FROM SaleFromDisplay
  WHERE OrderID = NEW.OrderID AND ProductID = NEW.ProductID;

  IF v_counter IS NULL THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Missing SaleFromDisplay mapping (Order, Product → Counter)';
  END IF;

  -- Số đang có trên quầy đó
  SELECT CurrentDisplayQty INTO v_on_counter
  FROM Display
  WHERE CounterID = v_counter AND ProductID = NEW.ProductID
  FOR UPDATE;

  IF v_on_counter IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product not displayed on selected counter';
  END IF;

  -- Tổng đã ghi cho sản phẩm này trong cùng đơn (trừ dòng cũ đang UPDATE)
  SELECT COALESCE(SUM(QuantitySold), 0) INTO v_other_in_order
  FROM OrderDetail
  WHERE OrderID = NEW.OrderID AND ProductID = NEW.ProductID AND OrderDetail.ProductID <> NEW.ProductID;

  -- Tổng lượng sau khi UPDATE phải nhỏ hơn lượng trên quầy
  IF (NEW.QuantitySold + v_other_in_order - OLD.QuantitySold) > v_on_counter THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Selling quantity exceeds current quantity on the counter';
  END IF;

  -- Kiểm tra UnitPrice > PurchasePrice
  IF NEW.UnitPrice <= (SELECT PurchasePrice FROM Product WHERE ProductID = NEW.ProductID) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'UnitPrice must be greater than Product.PurchasePrice';
  END IF;
END //

/* Tự động trừ số lượng trên quầy sau khi bán */
DROP TRIGGER IF EXISTS trg_orderdetail_deduct_display_ai //
CREATE TRIGGER trg_orderdetail_deduct_display_ai
AFTER INSERT ON OrderDetail
FOR EACH ROW
BEGIN
  DECLARE v_counter INT;

  SELECT CounterID INTO v_counter
  FROM SaleFromDisplay
  WHERE OrderID = NEW.OrderID AND ProductID = NEW.ProductID;

  IF v_counter IS NOT NULL THEN
    UPDATE Display
       SET CurrentDisplayQty = CurrentDisplayQty - NEW.QuantitySold
     WHERE CounterID = v_counter AND ProductID = NEW.ProductID;

    -- Không để âm (phòng khi concurrency)
    UPDATE Display
       SET CurrentDisplayQty = 0
     WHERE CounterID = v_counter AND ProductID = NEW.ProductID
       AND CurrentDisplayQty < 0;
  END IF;
END //

/* ==========================================================
   4) INVENTORY: số lượng không âm 
   ========================================================== */
DROP TRIGGER IF EXISTS trg_inventorylot_qty_bi //
CREATE TRIGGER trg_inventorylot_qty_bi
BEFORE INSERT ON InventoryLot
FOR EACH ROW
BEGIN
  IF NEW.Quantity < 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'InventoryLot.Quantity cannot be negative';
  END IF;
END //

DROP TRIGGER IF EXISTS trg_inventorylot_qty_bu //
CREATE TRIGGER trg_inventorylot_qty_bu
BEFORE UPDATE ON InventoryLot
FOR EACH ROW
BEGIN
  IF NEW.Quantity < 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'InventoryLot.Quantity cannot be negative';
  END IF;
END //

/* ==========================================================
   5) PROCEDURE: bổ sung hàng từ kho lên quầy
   ========================================================== */
DROP PROCEDURE IF EXISTS sp_refill_display //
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

    -- Lấy tổng số lượng hàng hiện có trong kho
    SELECT COALESCE(SUM(Quantity),0)
    INTO stock
    FROM InventoryLot il
    JOIN ProductBatch pb ON il.BatchID = pb.BatchID
    WHERE il.WarehouseID = p_WarehouseID AND pb.ProductID = p_ProductID;

    IF p_Quantity <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Refill quantity must be positive';
    END IF;

    IF stock < p_Quantity THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Not enough stock in warehouse to refill';
    ELSE
        SET remain = p_Quantity;
        -- Lặp qua các lô hàng để trừ hàng theo FIFO (xuất trước từ các lô hàng nhập vào sớm nhất)
        WHILE remain > 0 DO
            -- chọn ra lô hàng cũ nhất còn hàng
            SELECT il.BatchID, il.Quantity
            INTO b_id, b_qty
            FROM InventoryLot il
            JOIN ProductBatch pb ON il.BatchID = pb.BatchID
            WHERE il.WarehouseID = p_WarehouseID AND pb.ProductID = p_ProductID AND il.Quantity > 0
            ORDER BY pb.ReceivedDate ASC
            LIMIT 1;

            IF b_id IS NULL THEN
                SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Inconsistent inventory while refilling';
            END IF;

            -- Nếu lô đó có đủ hàng cho phần còn lại cần xuất → Trừ trực tiếp và kết thúc vòng lặp.
            IF b_qty >= remain THEN
                UPDATE InventoryLot
                SET Quantity = Quantity - remain
                WHERE WarehouseID = p_WarehouseID AND BatchID = b_id;
                SET remain = 0;
            -- Nếu lô không đủ, thì trừ hết lô đó rồi qua lô khác
            ELSE
                UPDATE InventoryLot
                SET Quantity = 0
                WHERE WarehouseID = p_WarehouseID AND BatchID = b_id;
                SET remain = remain - b_qty;
            END IF;
        END WHILE;

        UPDATE Display
        SET CurrentDisplayQty = CurrentDisplayQty + p_Quantity
        WHERE CounterID = p_CounterID AND ProductID = p_ProductID;
    END IF;
END //

/* ==========================================================
   6) PROCEDURE: giảm giá hàng gần hết hạn
   ========================================================== */
DROP PROCEDURE IF EXISTS sp_update_near_expiry_prices //
CREATE PROCEDURE sp_update_near_expiry_prices()
BEGIN
    DECLARE today DATE;
    SET today = CURDATE();

    -- Lương thực: hạn < 5 ngày -> giảm 50%
    UPDATE Product p
    JOIN Category c ON p.CategoryID = c.CategoryID
    JOIN ProductBatch pb ON pb.ProductID = p.ProductID
    SET p.SellingPrice = p.SellingPrice * 0.5
    WHERE c.CategoryName = 'Lương thực'
      AND DATEDIFF(pb.ReceivedDate + INTERVAL p.ShelfLifeDays DAY, today) < 5;

    -- Rau quả: hạn < 1 ngày -> giảm 50%
    UPDATE Product p
    JOIN Category c ON p.CategoryID = c.CategoryID
    JOIN ProductBatch pb ON pb.ProductID = p.ProductID
    SET p.SellingPrice = p.SellingPrice * 0.5
    WHERE c.CategoryName = 'Rau quả'
      AND DATEDIFF(pb.ReceivedDate + INTERVAL p.ShelfLifeDays DAY, today) < 1;
END //

-- Khôi phục DELIMITER về dấu chấm phẩy (;)
DELIMITER ;