# 📘 Hướng Dẫn Chi Tiết - Luồng Thao Tác E-Commerce System

## 🌐 Tổng Quan Hệ Thống

Hệ thống gồm 5 microservices:
- **API Gateway** (Port 8000) - Frontend & routing chính
- **Laptop Service** (Port 8001) - Quản lý sản phẩm laptop (PostgreSQL)
- **Mobile Service** (Port 8002) - Quản lý sản phẩm mobile (PostgreSQL)
- **Staff Service** (Port 8003) - Quản lý nhân viên & inventory (MySQL)
- **Customer Service** (Port 8004) - Quản lý tài khoản customer (MySQL)

---

## 🚀 Khởi Động Hệ Thống

### 1. Bắt đầu Docker
```bash
cd /workspaces/kiemtra01_03.09_duymd
docker-compose up -d
```

### 2. Kiểm tra trạng thái
```bash
docker ps  # Xem tất cả container đang chạy
docker logs api-gateway  # Xem logs
```

### 3. Tạo migrations (lần đầu tiên)
```bash
# Laptop Service
docker-compose exec laptop-service python manage.py makemigrations
docker-compose exec laptop-service python manage.py migrate

# Mobile Service
docker-compose exec mobile-service python manage.py makemigrations
docker-compose exec mobile-service python manage.py migrate

# Staff Service
docker-compose exec staff-service python manage.py makemigrations
docker-compose exec staff-service python manage.py migrate

# Customer Service
docker-compose exec customer-service python manage.py makemigrations
docker-compose exec customer-service python manage.py migrate

# API Gateway
docker-compose exec api-gateway python manage.py makemigrations
docker-compose exec api-gateway python manage.py migrate
```

### 4. Tạo admin user (tuỳ chọn)
```bash
docker-compose exec api-gateway python manage.py createsuperuser
# Nhập: username, email, password
```

---

## 🔐 Thông Tin Đăng Nhập & Database

### Database Credentials

| Service | Database Type | Database Name | User | Password | Host:Port |
|---------|---------------|---------------|------|----------|-----------|
| Laptop | PostgreSQL | laptop_db | postgres | postgres | db-postgres:5432 |
| Mobile | PostgreSQL | mobile_db | postgres | postgres | db-postgres:5432 |
| Staff | MySQL | staff_db | ecommerce_user | ecommerce_pass | db-mysql:3306 |
| Customer | MySQL | customer_db | ecommerce_user | ecommerce_pass | db-mysql:3306 |

### Tài Khoản Mặc Định

#### 👷 Staff Account (Cần tạo thủ công)
```bash
# Truy cập staff-service admin
docker-compose exec staff-service python manage.py shell

# Trong Django shell:
from app.models import Staff
Staff.objects.create(
    username="warehouse_mgr",
    email="manager@warehouse.com",
    full_name="Nguyễn Quản Lý",
    role="warehouse_manager",
    is_active=True
)
```

#### 👤 Customer Account (Tự động tạo khi đăng ký)
- Bạn sẽ tạo account trực tiếp qua giao diện Customer

---

## 🌐 Truy Cập Giao Diện

### 1. **Trang Chủ** 
```
🔗 http://localhost:8000
```
Hiển thị 3 lựa chọn:
- Staff Interface
- Customer Interface  
- Admin Panel

---

## 👷 LUỒNG STAFF (Quản Lý Kho & Sản Phẩm)

### Truy Cập Giao Diện Staff
```
🔗 http://localhost:8000/gateway/staff/
```

### Chức Năng Staff

#### 1️⃣ **Xem Danh Sách Sản Phẩm**
- Hiển thị tất cả **Laptop** từ laptop-service
- Hiển thị tất cả **Mobile** từ mobile-service
- Thấy số lượng tổng cộng của từng loại

**Thông tin sản phẩm hiển thị:**
- ID sản phẩm
- Tên sản phẩm
- Giá
- Số lượng tồn kho
- Mô tả

#### 2️⃣ **Cập Nhật Stock**
Nhấn vào "Update Stock" hoặc form cập nhật:

**Dữ liệu cần nhập:**
- Service Type: `laptop` hoặc `mobile`
- Product ID: ID của sản phẩm
- New Stock: Số lượng mới
- Action: `add` (thêm) hoặc `set` (đặt lại)

**Ví dụ:**
```
Service: laptop
Product ID: 1
New Stock: 50
Action: set
```

#### 3️⃣ **Log Import**
Xem lịch sử tất cả các thao tác cập nhật stock:
- Ai cập nhật (Staff ID)
- Cập nhật loại sản phẩm gì
- Cập nhật bao nhiêu
- Trạng thái (Success/Failed)
- Thời gian

### Staff API Endpoints

| Method | Endpoint | Chức Năng |
|--------|----------|----------|
| GET | `/api/staff/` | Liệt kê tất cả nhân viên |
| GET | `/api/staff/{id}/` | Chi tiết nhân viên |
| POST | `/api/import/` | Tạo import log mới |
| GET | `/api/import/` | Liệt kê import logs |
| GET | `/api/import/{id}/` | Chi tiết import log |

---

## 🛍️ LUỒNG CUSTOMER (Mua Sắm)

### Truy Cập Giao Diện Customer
```
🔗 http://localhost:8000/gateway/customer/
```

### Chức Năng Customer

#### 1️⃣ **Đăng Ký Tài Khoản Mới**
- Truy cập `/gateway/customer/`
- Nhấn "Sign Up"
- Nhập thông tin:
  - Username (duy nhất)
  - Email (duy nhất)
  - First Name
  - Last Name
  - Password (mật khẩu mạnh)
  - Confirm Password

**Dữ liệu sẽ lưu trong Customer Service:**
```python
{
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "",  # Sẽ cập nhật sau
  "address": "",
  "city": "",
  "country": "",
  "postal_code": "",
  "is_verified": true,
  "created_at": "2026-03-24T01:50:00Z"
}
```

#### 2️⃣ **Đăng Nhập**
- Nhập Username/Email
- Nhập Password
- Hệ thống sẽ verify với Customer Service

#### 3️⃣ **Xem Danh Sách Sản Phẩm**
Sau khi đăng nhập:

**Xem Laptop:**
```
🔗 http://localhost:8000/gateway/customer/products/laptop/
```
- Danh sách tất cả laptop đang có
- Thông tin: ID, Tên, Giá, Stock, Mô tả

**Xem Mobile:**
```
🔗 http://localhost:8000/gateway/customer/products/mobile/
```
- Danh sách tất cả mobile đang có  
- Thông tin: ID, Tên, Giá, Stock, Mô tả

#### 4️⃣ **Thêm Vào Giỏ Hàng**
Nhấn "Add to Cart" trên sản phẩm:

**Dữ liệu:**
```
{
  "product_id": 1,
  "product_type": "laptop",  # hoặc "mobile"
  "quantity": 2,
  "price": 999.99
}
```

#### 5️⃣ **Xem Giỏ Hàng**
```
🔗 http://localhost:8000/gateway/customer/cart/
```
Hiển thị:
- Danh sách sản phẩm trong giỏ
- Số lượng từng sản phẩm
- Giá từng sản phẩm
- **Tổng giá trị giỏ hàng**

#### 6️⃣ **Xóa Khỏi Giỏ Hàng**
- Nhấn "Remove" trên item muốn xóa
- Nhập số lượng cần xóa hoặc xóa hết

#### 7️⃣ **Checkout**
- Nhấn nút "Checkout"
- Xác nhận thông tin giao hàng:
  - Phone
  - Address
  - City
  - Country
  - Postal Code
- Nhấn "Place Order"
- **Order được tạo** (ID, date, status: pending)

#### 8️⃣ **Xem Lịch Sử Đơn Hàng**
```
🔗 http://localhost:8000/gateway/customer/orders/
```
Hiển thị:
- Order ID
- Ngày tạo
- Trạng thái (pending/processing/shipped/delivered/cancelled)
- Tổng giá trị
- Chi tiết sản phẩm trong đơn

### Customer API Endpoints

| Method | Endpoint | Chức Năng |
|--------|----------|----------|
| POST | `/api/register/` | Đăng ký tài khoản mới |
| POST | `/api/login/` | Đăng nhập |
| POST | `/api/logout/` | Đăng xuất |
| GET | `/api/profile/` | Xem thông tin hồ sơ |
| PUT | `/api/profile/` | Cập nhật thông tin |
| GET | `/api/cart/` | Xem giỏ hàng |
| POST | `/api/cart/add/` | Thêm vào giỏ |
| POST | `/api/cart/remove/` | Xóa khỏi giỏ |
| POST | `/api/orders/` | Tạo đơn hàng |
| GET | `/api/orders/` | Liệt kê đơn hàng |
| GET | `/api/orders/{id}/` | Chi tiết đơn hàng |

---

## 📦 LUỒNG SẢN PHẨM (Laptop & Mobile)

### Laptop Service API
```
Base URL: http://localhost:8001/api/laptops/
```

| Method | Endpoint | Chức Năng |
|--------|----------|----------|
| GET | `/` | Liệt kê tất cả laptop |
| GET | `/{id}/` | Chi tiết laptop |
| POST | `/` | Tạo laptop mới (Admin) |
| PUT | `/{id}/` | Cập nhật laptop (Admin) |
| DELETE | `/{id}/` | Xóa laptop (Admin) |

**Dữ liệu Laptop:**
```json
{
  "id": 1,
  "name": "Dell XPS 13",
  "description": "Ultra-portable laptop",
  "price": 999.99,
  "stock": 50,
  "specifications": {
    "cpu": "Intel Core i7",
    "ram": "16GB",
    "storage": "512GB SSD",
    "display": "13.3 inch FHD"
  }
}
```

### Mobile Service API
```
Base URL: http://localhost:8002/api/mobiles/
```

| Method | Endpoint | Chức Năng |
|--------|----------|----------|
| GET | `/` | Liệt kê tất cả mobile |
| GET | `/{id}/` | Chi tiết mobile |
| POST | `/` | Tạo mobile mới (Admin) |
| PUT | `/{id}/` | Cập nhật mobile (Admin) |
| DELETE | `/{id}/` | Xóa mobile (Admin) |

**Dữ liệu Mobile:**
```json
{
  "id": 1,
  "name": "iPhone 15 Pro",
  "description": "Latest iPhone model",
  "price": 999.99,
  "stock": 100,
  "specifications": {
    "processor": "A17 Pro",
    "ram": "8GB",
    "storage": "256GB",
    "display": "6.1 inch Super Retina"
  }
}
```

---

## 🔄 Luồng Thao Tác Hoàn Chỉnh (End-to-End)

### Scenario: Khách Hàng Mua Laptop

1. **Staff Cập Nhật Stock**
   ```
   Staff vào http://localhost:8000/gateway/staff/
   → Cập nhật Laptop ID 1, Stock = 50
   → Lưu vào Staff Service
   ```

2. **Khách Hàng Đăng Ký & Đăng Nhập**
   ```
   Customer vào http://localhost:8000/gateway/customer/
   → Đăng ký account mới → Đăng nhập
   ```

3. **Khách Hàng Xem & Thêm Sản Phẩm**
   ```
   Xem Laptop → Thêm Laptop ID 1 (qty: 2) vào giỏ
   → Giỏ hàng update từ Cart Service
   ```

4. **Khách Hàng Checkout**
   ```
   Xem giỏ → Nhập thông tin giao hàng
   → Nhấn Checkout → Order được tạo
   ```

5. **Order Được Xử Lý**
   ```
   Order ID được tạo → Status: pending
   → Stock giảm 2 (50 - 2 = 48) trên Laptop Service
   → Customer nhận Order Confirmation
   ```

---

## ⚙️ Admin Panel

### Truy Cập
```
🔗 http://localhost:8000/admin/
Username: (admin username)
Password: (admin password)
```

### Quản Lý Trong Admin

#### 1️⃣ **Quản Lý Customers**
Xem/Edit/Delete tất cả customer accounts

#### 2️⃣ **Quản Lý Import Logs**
Xem lịch sử cập nhật stock của staff

#### 3️⃣ **Quản Lý Search History** 
Xem lịch sử tìm kiếm của customers

#### 4️⃣ **Quản Lý Django Models**
Từ Django Admin của từng service

---

## 🐛 Troubleshooting

### Vấn đề: Service không kết nối được
```bash
# Check logs
docker logs service-name

# Restart container
docker-compose restart service-name
```

### Vấn đề: Database connection error
```bash
# Kiểm tra database đang chạy
docker ps | grep db-

# Check database logs
docker logs db-postgres
docker logs db-mysql
```

### Vấn đề: Migration error
```bash
# Xóa migration files (nếu cần)
find . -path "*/migrations/*.py" ! -name "__init__.py" -delete

# Tạo lại migrations
docker-compose exec service-name python manage.py makemigrations
docker-compose exec service-name python manage.py migrate
```

### Vấn đề: Port đã được dùng
```bash
# Tìm process dùng port
lsof -i :8000

# Kill process
kill -9 PID
```

---

## 📊 Monitoring

### Kiểm tra Health của Services
```bash
curl http://localhost:8000/health/  # API Gateway health
curl http://localhost:8001/health/ # Laptop Service health
curl http://localhost:8002/health/ # Mobile Service health
curl http://localhost:8003/health/ # Staff Service health
curl http://localhost:8004/health/ # Customer Service health
```

### Xem Logs Real-time
```bash
docker-compose logs -f api-gateway
docker-compose logs -f laptop-service
docker-compose logs -f staff-service
```

---

## 🔗 Tham Khảo Nhanh

| Giao Diện | URL | Mô Tả |
|-----------|-----|-------|
| Trang Chủ | http://localhost:8000 | Chọn giao diện |
| Staff | http://localhost:8000/gateway/staff/ | Quản lý kho |
| Customer | http://localhost:8000/gateway/customer/ | Mua sắm |
| Admin | http://localhost:8000/admin/ | Quản trị hệ thống |
| Laptop API | http://localhost:8001/api/laptops/ | API sản phẩm laptop |
| Mobile API | http://localhost:8002/api/mobiles/ | API sản phẩm mobile |
| Staff API | http://localhost:8003/api/staff/ | API nhân viên |
| Customer API | http://localhost:8004/api/ | API khách hàng |

---

## 📝 Ghi Chú

- **Tất cả services đều chạy port 8000 trên container, được map ra port khác trên host**
- **Database được khởi tạo tự động thông qua init scripts**
- **CORS đã được cấu hình để cho phép cross-service requests**
- **JWT tokens có thể được config trong settings.py của từng service**

---

**Cập nhật lần cuối:** 24/03/2026
