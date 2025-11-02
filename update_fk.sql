-- 1. Xóa ràng buộc khóa ngoại cũ: fk_manageproduct_employee
ALTER TABLE ManageProduct
DROP FOREIGN KEY fk_manageproduct_employee; 

-- 2. Thêm lại ràng buộc khóa ngoại mới với ON DELETE CASCADE
-- Xóa Employee sẽ tự động xóa bản ghi phân công quản lý (ManageProduct) liên quan.
ALTER TABLE ManageProduct
ADD CONSTRAINT fk_manageproduct_employee
FOREIGN KEY (EmployeeID) REFERENCES Employee (EmployeeID)
ON DELETE CASCADE;