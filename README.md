# Hệ thống quản lý siêu thị bán lẻ

Hệ thống quản lý siêu thị bán lẻ được xây dựng bằng FastAPI, Jinja2, MySQL và Docker.

## Yêu cầu bài toán:

### Các yêu cầu tối thiểu về CSDL bao gồm:

• Thông tin cơ bản về nhân viên, các hàng hóa thuộc các chủng loại khác nhau, quầy đựng
hàng hóa, nhà cung cấp hàng hóa, kho hàng hóa, khách hàng (khách hàng có thẻ thành viên).
• Các nhân viên bán hàng cho khách, và quản lý các hàng hóa.
• Các hàng hóa được lưu trữ trong kho (sau khi nhập hàng), và được bày bán trên các quầy
hàng. Mỗi quầy hàng chỉ bày bán một số lượng nhất định đối với mỗi hàng hóa. Mỗi hàng hóa
được bày bán tại một vị trí nhất định trên mỗi quầy hàng. Thông tin về số lượng bày bán tối đa
và vị trí bày bán cho từng sản phẩm trên mỗi quầy hàng cần phải được thể hiện trong CSDL.
Giá bán hàng hóa phải lớn hơn giá nhập.
• Mỗi quầy hàng chỉ bày bán các hàng hóa thuộc cùng chủng loại (văn phòng phẩm, đồ gia
dụng, đồ điện tử, đồ bếp, thực phẩm, đồ uống,….).
• Lương của các nhân viên được trả theo từng vị trí, bằng lương cơ bản cộng lương theo giờ
phục vụ trong siêu thị.
• Học viên nhập đầy đủ dữ liệu cho siêu thị trong khoảng thời gian tối thiểu 1 tháng.

### Các yêu cầu tối thiểu về ứng dụng:

• Thực hiện các chức năng thêm/xoá/sửa/tìm kiếm các đối tượng trong hệ thống như hàng hóa
trong kho và hàng hóa trên quầy hàng, khách hàng, nhà cung cấp, nhân viên v.v. với các ràng
buộc được nêu như trong CSDL.
• Chức năng bổ sung hàng hóa vào quầy hàng từ kho. Lượng hàng hóa bổ sung vào quầy
hàng không được vượt quá số lượng hàng hóa trong kho. Khi số lượng hàng hóa tại quầy
hàng thấp hơn một ngưỡng thì sẽ hiển thị cảnh báo về việc cần bổ sung hàng hóa lên quầy.
Khi hàng hóa được khách hàng thanh toán, số lượng hàng hóa đã bán được cập nhật vào số
lượng hàng hóa sẵn có trên quầy. Tổng số lượng hàng hóa thanh toán không được vượt quá
số hàng hóa sẵn có trên quầy.
• Liệt kê các hàng hóa thuộc một chủng loại nào đó, hoặc thuộc một quầy hàng nào đó, sắp xếp
theo thứ tự tăng dần số lượng còn lại của mỗi hàng hóa đang có trên quầy hàng, hoặc sắp
xếp theo số lượng được mua trong ngày.
• Liệt kê toàn bộ hàng hóa sắp hết trên quầy (ngưỡng số lượng để xếp loại sắp hết tùy từng
loại mặt hàng) nhưng vẫn còn trong kho.
• Liệt kê toàn bộ sản phẩm đã hết hàng trong kho nhưng vẫn còn hàng trên quầy.
• Liệt kê toàn bộ hàng hóa, sắp xếp theo thứ tự tăng dần số lượng tổng trên quầy lẫn trong kho.
• Liệt kê hàng hóa, sắp xếp theo thứ tự giảm dần doanh thu của từng hàng hóa trong một tháng
cụ thể.
• Tìm thông tin của các hàng hóa đã quá hạn bán. Hạn bán hàng của mỗi hàng hóa được xác
định bằng số ngày từ lúc nhập kho đến thời điểm hiện tại trừ đi hạn sử dụng của mỗi hàng
hóa. Hiệu số này phải lớn hơn một ngưỡng nào đó thì hàng hóa mới còn hạn bán hàng.
• Cập nhật giá cho các hàng hóa gần hết hạn bán. Mỗi loại hàng hóa có quy tắc giảm giá khác
nhau, ví dụ: lương thực thuộc đồ khô còn hạn dưới 5 ngày thì giảm 50%, nhưng các loại rau
quả thì phải dưới 1 ngày thì mới giảm 50%.
• Hiện thị thông tin của các khách hàng thân thiết và chia hạng cho các khách hàng dựa trên
tổng số tiền mà họ đã tiêu trong siêu thị.
• Hiển thị thông tin của các nhân viên và xếp hạng nhân viên dựa trên doanh số bán hàng của
họ theo từng tháng.
• Hiển thị thông tin của các nhà cung cấp và xếp hạng các nhà cung cấp dựa trên tổng doanh
số hàng hóa từ các nhà cung cấp đó.
• Các ràng buộc số lượng bản ghi trong CSDL cũng cần phải được thể hiện trong ứng dụng.

## Công nghệ sử dụng

- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: Jinja2 Templates + Bootstrap 5
- **Database**: MySQL 8.0
- **Package Manager**: uv
- **Containerization**: Docker & Docker Compose
- **Database Access**: Raw SQL với aiomysql (Async)

## Cài đặt và chạy

### Yêu cầu hệ thống

- Python 3.11+
- MySQL 8.0
- Conda (Python package manager)

### Chạy local development (Khuyến nghị)

1. Clone repository:

```bash
git clone <repository-url>
cd supermarket-management
```

2. Tạo và kích hoạt conda environment:

```bash
# Tạo conda environment mới
conda create -n supermarket python=3.11
conda activate supermarket

# Cấp quyền thực thi cho scripts
chmod +x setup.sh start.sh stop.sh

# Chạy script cài đặt
./setup.sh
```

3. Cài đặt MySQL và tạo database:

```bash
# macOS
brew install mysql
brew services start mysql

# Ubuntu/Debian
sudo apt-get install mysql-server
sudo systemctl start mysql

# Tạo database và user
mysql -u root -p
```

Trong MySQL console:
```sql
CREATE DATABASE IF NOT EXISTS supermarket_db;
CREATE USER IF NOT EXISTS 'supermarket_user'@'localhost' IDENTIFIED BY 'supermarket_pass';
GRANT ALL PRIVILEGES ON supermarket_db.* TO 'supermarket_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

4. Chạy hệ thống:

```bash
# Đảm bảo conda environment đã được kích hoạt
conda activate supermarket

# Khởi động hệ thống
./start.sh

# Dừng hệ thống
./stop.sh
```

5. Truy cập ứng dụng:

- **Web interface**: http://localhost:8000
- **API documentation**: http://localhost:8000/api/docs
- **API Redoc**: http://localhost:8000/api/redoc
- **Dashboard**: http://localhost:8000/dashboard
- **Products**: http://localhost:8000/products
- **Orders**: http://localhost:8000/orders
- **Inventory**: http://localhost:8000/inventory
- **Reports**: http://localhost:8000/reports

### Chạy với Docker (Tùy chọn)

1. Chạy hệ thống:

```bash
# Sử dụng script tự động
chmod +x start.sh
./start.sh

# Hoặc chạy thủ công
docker-compose up --build
```

### Scripts có sẵn

- `./setup.sh` - Cài đặt dependencies và cấu hình môi trường (chỉ cài đặt khi cần thiết)
- `./start.sh` - Khởi động hệ thống (local mode, kiểm tra dependencies tự động)
- `./stop.sh` - Dừng hệ thống
- `./install_deps.sh` - Cài đặt dependencies thủ công (nếu cần)
- `./run_init_data.sh` - Chạy khởi tạo dữ liệu mẫu (tự động)
- `init_database.py` - Script khởi tạo database với các tùy chọn

## Khởi tạo Database

### Script khởi tạo thống nhất

Hệ thống sử dụng script `init_database.py` để khởi tạo database với các tùy chọn:

```bash
# Tạo schema database
python init_database.py schema

# Chỉ load dữ liệu mẫu (cần schema đã tồn tại)
python init_database.py data

# Tạo schema và load dữ liệu (mặc định)
python init_database.py all
# hoặc
python init_database.py
```

### Script tự động

```bash
# Cấp quyền thực thi
chmod +x run_init_data.sh

# Chạy khởi tạo dữ liệu tự động
./run_init_data.sh
```

### Các file database

- `init_schema.sql` - Định nghĩa cấu trúc database (tables, foreign keys, constraints)
- `init_data.sql` - Dữ liệu mẫu cho testing và demo
- `supermarket_triggers.sql` - Database triggers cho business logic
- `init_database.py` - Script Python thống nhất để khởi tạo

## Cấu trúc dự án

```
supermarket-management/
├── app/
│   ├── api/                 # API endpoints
│   │   ├── endpoints/       # Individual endpoint modules
│   │   └── routes.py        # API router
│   ├── core/               # Core configuration
│   │   ├── config.py       # Settings
│   │   └── database.py      # Raw SQL database operations
│   ├── models/             # Dataclass models (không phải SQLAlchemy)
│   ├── schemas/            # Pydantic schemas
│   ├── services/           # Business logic với raw SQL
│   ├── static/             # Static files (CSS, JS)
│   ├── templates/          # Jinja2 templates
│   ├── web/                # Web routes
│   └── main.py             # FastAPI application
├── docker-compose.yml      # Docker Compose configuration
├── Dockerfile              # Docker image definition
├── init_schema.sql         # Database schema definition
├── init_data.sql           # Sample data for testing
├── init_database.py        # Database initialization script (unified)
├── run_init_data.sh        # Automated data initialization script
├── supermarket_triggers.sql # Database triggers
├── pyproject.toml         # Python project configuration
└── README.md              # This file
```

## API Endpoints

### Products API

- `GET /api/products/` - Lấy danh sách sản phẩm
- `GET /api/products/{id}` - Lấy thông tin sản phẩm theo ID
- `POST /api/products/` - Tạo sản phẩm mới
- `PUT /api/products/{id}` - Cập nhật sản phẩm
- `DELETE /api/products/{id}` - Xóa sản phẩm
- `GET /api/products/expiring/list` - Lấy sản phẩm sắp hết hạn
- `POST /api/products/expiring/update-prices` - Cập nhật giá sản phẩm sắp hết hạn

### Orders API

- `GET /api/orders/` - Lấy danh sách đơn hàng
- `GET /api/orders/{id}` - Lấy thông tin đơn hàng theo ID
- `POST /api/orders/` - Tạo đơn hàng mới
- `GET /api/orders/{id}/details` - Lấy chi tiết đơn hàng
- `GET /api/orders/sales/daily` - Lấy doanh số ngày
- `GET /api/orders/sales/monthly` - Lấy doanh số tháng

### Inventory API

- `GET /api/inventory/` - Lấy thông tin tồn kho
- `POST /api/inventory/` - Tạo/cập nhật tồn kho
- `PUT /api/inventory/product/{id}/warehouse/{id}` - Cập nhật số lượng tồn kho
- `POST /api/inventory/product/{id}/warehouse/{id}/add` - Thêm hàng vào kho
- `POST /api/inventory/product/{id}/warehouse/{id}/remove` - Lấy hàng ra khỏi kho
- `GET /api/inventory/low-stock` - Lấy sản phẩm sắp hết trong kho

### Display API

- `GET /api/display/` - Lấy thông tin trưng bày sản phẩm
- `POST /api/display/` - Tạo thông tin trưng bày
- `PUT /api/display/counter/{id}/product/{id}` - Cập nhật trưng bày
- `POST /api/display/counter/{id}/product/{id}/restock` - Bổ sung hàng lên quầy
- `POST /api/display/counter/{id}/product/{id}/sell` - Bán sản phẩm từ quầy
- `GET /api/display/low-stock` - Lấy sản phẩm sắp hết trên quầy

### Reports API

- `GET /api/reports/products/sales-ranking` - Xếp hạng sản phẩm theo doanh thu
- `GET /api/reports/customers/ranking` - Xếp hạng khách hàng theo chi tiêu
- `GET /api/reports/suppliers/ranking` - Xếp hạng nhà cung cấp theo doanh thu
- `GET /api/reports/employees/sales-ranking` - Xếp hạng nhân viên theo doanh số
- `GET /api/reports/inventory/low-stock-alerts` - Cảnh báo hàng sắp hết
- `GET /api/reports/products/expiring` - Sản phẩm sắp hết hạn
- `GET /api/reports/sales/daily-summary` - Tóm tắt doanh số ngày
- `GET /api/reports/sales/monthly-summary` - Tóm tắt doanh số tháng

## Cơ sở dữ liệu

### Raw SQL Implementation

Hệ thống sử dụng **raw SQL queries** thay vì ORM để có kiểm soát hoàn toàn về database operations:

- **Connection Pool**: Sử dụng `aiomysql` connection pool
- **Raw SQL**: Tất cả database operations được viết bằng SQL thuần
- **Service Layer**: Business logic được tách riêng trong service classes
- **Dataclasses**: Models được định nghĩa bằng Python dataclasses

## Thực thể & thuộc tính (PK, FK)
	1.	Position

	•	PositionID (PK), PositionName, BaseSalary, HourlyRate
(để tính lương theo vị trí)

	2.	Employee

	•	EmployeeID (PK), PositionID (FK→Position)

	3.	EmployeeSalary

	•	SalaryYear, SalaryMonth, EmployeeID (PK, FK→Employee), HoursWorked
(lương tháng = BaseSalary (từ Position) + HourlyRate * HoursWorked — tính ở mức ứng dụng/báo cáo)

	4.	Customer

	•	CustomerID (PK), FullName, Phone, Address

	5.	MemberCard (mỗi khách 1 thẻ)

	•	CardNumber (PK), IssueDate, ExpiryDate, CustomerID (FK→Customer)

	6.	Supplier

	•	SupplierID (PK), SupplierName

	7.	Category

	•	CategoryID (PK), CategoryName

	8.	Product

	•	ProductID (PK), ProductName, PurchasePrice, SellingPrice, SupplierID (FK→Supplier), CategoryID (FK→Category), ShelfLifeDays
(hạn sử dụng mỗi hàng hóa)

	9.	Warehouse

	•	WarehouseID (PK), WarehouseName, Location

	10.	ProductBatch (nhập hàng theo lô – bắt buộc để có “ngày nhập”)

	•	BatchID (PK), ProductID (FK→Product), SupplierID (FK→Supplier), ReceivedDate, UnitCost, QuantityIn
(HSD còn lại = ShelfLifeDays – số ngày từ ReceivedDate tới hiện tại; đủ để tìm “quá hạn” & giảm giá theo loại)

	11.	InventoryLot (tồn theo kho & lô)

	•	WarehouseID (PK, FK→Warehouse), BatchID (PK, FK→ProductBatch), Quantity

	12.	Counter (Quầy)

	•	CounterID (PK), CounterName, Location, CategoryID (FK→Category)
(mỗi quầy chỉ bày 1 chủng loại)

	13.	Display (sản phẩm bày trên quầy)

	•	CounterID (PK, FK→Counter), ProductID (PK, FK→Product), MaxDisplayQty, CurrentDisplayQty, RefillThreshold, DisplayPosition
(cần CurrentDisplayQty + RefillThreshold để cảnh báo sắp hết và không bán vượt số trên quầy)

	14.	Order

	•	OrderID (PK), OrderDate, CustomerID (FK→Customer), EmployeeID (FK→Employee)

	15.	OrderDetail (N–N giữa Order và Product)

	•	OrderID (PK, FK→Order), ProductID (PK, FK→Product), QuantitySold, UnitPrice

	16.	ManageProduct (N–N giữa Employee và Product)

	•	EmployeeID (PK, FK→Employee), ProductID (PK, FK→Product), AssignedDate (nếu muốn bạn có thể bỏ, không bắt buộc)

Quan hệ chính (cardinality)
	•	Position 1–N Employee
	•	Employee 1–N EmployeeSalary; Employee 1–N Order
	•	Customer 1–1 MemberCard; Customer 1–N Order
	•	Supplier 1–N Product; Supplier 1–N ProductBatch
	•	Category 1–N Product; Category 1–N Counter
	•	Product 1–N ProductBatch; Product N–N Counter qua Display
	•	Warehouse 1–N InventoryLot; ProductBatch 1–N InventoryLot
	•	Order 1–N OrderDetail; Product 1–N OrderDetail
	•	Employee N–N Product qua ManageProduct

## Tính năng chính

### 1. Quản lý sản phẩm

- Thêm/sửa/xóa sản phẩm
- Quản lý danh mục và nhà cung cấp
- Theo dõi hạn sử dụng
- Tự động giảm giá sản phẩm sắp hết hạn

### 2. Quản lý tồn kho

- Theo dõi số lượng hàng trong kho
- Cảnh báo hàng sắp hết
- Quản lý nhiều kho hàng
- Bổ sung hàng từ kho lên quầy

### 3. Quản lý đơn hàng

- Tạo đơn hàng mới
- Theo dõi chi tiết đơn hàng
- Tính toán doanh thu
- Quản lý phương thức thanh toán

### 4. Báo cáo và thống kê

- Xếp hạng sản phẩm theo doanh thu
- Xếp hạng khách hàng theo chi tiêu
- Xếp hạng nhân viên theo doanh số
- Báo cáo doanh số theo thời gian
- Cảnh báo hàng sắp hết

### 5. Giao diện web

- Dashboard tổng quan
- Quản lý sản phẩm trực quan
- Tạo đơn hàng dễ dàng
- Xem báo cáo chi tiết

## Dữ liệu mẫu

Hệ thống tự động tạo dữ liệu mẫu bao gồm:

- **3 chức vụ nhân viên**: Thu ngân, Bán hàng, Quản lý quầy
- **3 nhân viên** với các chức vụ khác nhau
- **3 khách hàng** với thông tin đầy đủ
- **3 nhà cung cấp**: Vinamilk, PepsiCo, Acecook
- **3 danh mục sản phẩm**: Đồ uống, Thực phẩm khô, Rau quả
- **4 sản phẩm mẫu** với giá nhập và bán
- **2 kho hàng**: Hà Nội, Hải Phòng
- **3 quầy hàng** theo danh mục
- **7 đơn hàng mẫu** với chi tiết
- **Dữ liệu tồn kho và trưng bày** đầy đủ

### Khởi tạo dữ liệu mẫu

```bash
# Cách 1: Sử dụng script tự động (khuyến nghị)
./run_init_data.sh

# Cách 2: Sử dụng script Python
python init_database.py all

# Cách 3: Chỉ load dữ liệu (cần schema đã có)
python init_database.py data
```

## Lưu ý quan trọng

1. **Raw SQL**: Hệ thống sử dụng 100% raw SQL, không dùng ORM
2. **Database Init**: Sử dụng `init_database.py` thống nhất để khởi tạo schema và dữ liệu
3. **Script Arguments**: 
   - `schema`: Chỉ tạo database schema
   - `data`: Chỉ load dữ liệu mẫu (cần schema có sẵn)
   - `all`: Tạo schema + load dữ liệu (mặc định)
4. **Docker**: Khuyến nghị sử dụng Docker để chạy hệ thống
5. **Database**: MySQL 8.0 với các ràng buộc và triggers tự động
6. **API**: RESTful API với FastAPI và Swagger documentation
7. **Data Reset**: Mỗi lần chạy `init_data.sql` sẽ xóa dữ liệu cũ và tạo lại từ đầu
