# 🏢 E-Commerce Microservices System

**Một hệ thống thương mại điện tử hiện đại xây dựng với Django Microservices Architecture**

## ✨ Tính Năng Chính

- 🛍️ **Mua sắm online** - Khách hàng mua laptop & điện thoại
- 👷 **Quản lý kho** - Staff quản lý inventory tương thời
- 🔐 **Xác thực người dùng** - JWT + Session-based authentication
- 🗄️ **Multi-database** - PostgreSQL cho products, MySQL cho users
- 📊 **Microservices** - 5 services độc lập, dễ mở rộng
- 🐳 **Docker Compose** - Khởi động toàn bộ hệ thống 1 lệnh

---

## 📋 Kiến Trúc

```
┌─────────────────────────────────────────────────────────────┐
│                   API Gateway (Port 8000)                    │
│          Frontend + Request Routing + Proxy Layer           │
└──────────────────┬──────────────────────────────────────────┘
                   │
        ┌──────────┼──────────┬──────────┬──────────┐
        │          │          │          │          │
   Laptop     Mobile       Staff    Customer   Cart
   (8001)      (8002)      (8003)   (8004)   (Optional)
   
   PostgreSQL          MySQL
   ┌─────────────┐     ┌─────────────┐
   │ laptop_db   │     │ staff_db    │
   │ mobile_db   │     │ customer_db │
   └─────────────┘     └─────────────┘
```

---

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/dy-rgb/kiemtra01_03.09_duymd.git
cd kiemtra01_03.09_duymd
```

### 2. Khởi Động Services
```bash
docker-compose up -d
```

### 3. Tạo Migrations & Database
```bash
# Laptop Service
docker-compose exec laptop-service python manage.py migrate

# Mobile Service  
docker-compose exec mobile-service python manage.py migrate

# Staff Service
docker-compose exec staff-service python manage.py migrate

# Customer Service
docker-compose exec customer-service python manage.py migrate

# API Gateway
docker-compose exec api-gateway python manage.py migrate
```

### 4. Truy Cập Hệ Thống
```
🏠 Trang Chủ: http://localhost:8000
👷 Staff: http://localhost:8000/gateway/staff/
🛍️  Customer: http://localhost:8000/gateway/customer/
⚙️  Admin: http://localhost:8000/admin/
```

---

## 📚 Hướng Dẫn Chi Tiết

Xem file **[WORKFLOW_GUIDE.md](./WORKFLOW_GUIDE.md)** để có hướng dẫn hoàn chỉnh:
- Thông tin đăng nhập
- Luồng thao tác Staff
- Luồng thao tác Customer
- API endpoints
- Troubleshooting

---

## 📦 Services

### 1. **API Gateway** (Django)
- 🌐 Frontend HTML/CSS
- 🔄 Request routing đến services
- 📱 Giao diện Staff & Customer
- Port: **8000**

### 2. **Laptop Service** (Django REST API)
- 📋 CRUD Laptop products
- 💾 PostgreSQL database
- 🔍 Search & filter
- Port: **8001**

### 3. **Mobile Service** (Django REST API)
- 📋 CRUD Mobile products
- 💾 PostgreSQL database
- 🔍 Search & filter
- Port: **8002**

### 4. **Staff Service** (Django)
- 👷 Quản lý nhân viên
- 📝 Import logs & inventory
- 💾 MySQL database
- 🔐 Role-based access
- Port: **8003**

### 5. **Customer Service** (Django)
- 👤 Quản lý tài khoản customer
- 🛒 Shopping cart
- 📦 Order management
- 💾 MySQL database
- Port: **8004**

---

## 🗄️ Database Schema

### PostgreSQL (Laptop & Mobile Services)
```
laptop_db/
├── products
│   ├── id (Primary Key)
│   ├── name
│   ├── price
│   ├── stock
│   └── specifications (JSON)
│
mobile_db/
└── products
    ├── id
    ├── name
    ├── price
    ├── stock
    └── specifications (JSON)
```

### MySQL (Staff & Customer Services)
```
staff_db/
├── staff
│   ├── id
│   ├── username (unique)
│   ├── email (unique)
│   ├── role (Warehouse Manager, Staff, Checker)
│   └── is_active
│
├── import_logs
│   ├── id
│   ├── staff_id (FK)
│   ├── service_type
│   ├── product_id
│   ├── quantity
│   ├── status (pending, success, failed)
│   └── created_at

customer_db/
├── customers (extends Django User)
│   ├── id (UUID)
│   ├── username
│   ├── email
│   ├── first_name
│   ├── last_name
│   ├── phone
│   ├── address
│   ├── city
│   ├── country
│   └── postal_code
│
├── search_history
│   ├── id
│   ├── customer_id (FK)
│   ├── query
│   └── results_count
```

---

## 🔐 Default Credentials

### Database
| Service | Type | DB Name | User | Password |
|---------|------|---------|------|----------|
| Laptop/Mobile | PostgreSQL | laptop_db, mobile_db | postgres | postgres |
| Staff/Customer | MySQL | staff_db, customer_db | ecommerce_user | ecommerce_pass |

### API Gateway Admin
```
Username: (tạo bằng: docker-compose exec api-gateway python manage.py createsuperuser)
Email: (tuỳ chọn)
Password: (tuỳ chọn)
```

---

## 🔧 Cấu Trúc Thư Mục

```
kiemtra01_03.09_duymd/
├── api-gateway/                    # Frontend & routing
│   ├── app/
│   │   ├── views.py                # View logic
│   │   ├── models.py               # Data models
│   │   ├── urls.py                 # URL routing
│   │   └── templates/
│   │       ├── index.html          # Home page
│   │       ├── staff.html          # Staff interface
│   │       └── customer.html       # Customer interface
│   ├── api_gateway/
│   │   ├── settings.py
│   │   └── urls.py
│   └── manage.py
│
├── laptop-service/                 # Laptop products
│   ├── app/
│   │   ├── views.py                # API views
│   │   ├── models.py               # Laptop model
│   │   ├── serializers.py          # DRF serializers
│   │   └── urls.py
│   ├── laptop_project/settings.py
│   └── manage.py
│
├── mobile-service/                 # Mobile products
│   └── (structure tương tự laptop-service)
│
├── staff-service/                  # Staff & inventory
│   ├── app/
│   │   ├── views.py
│   │   ├── models.py               # Staff, ImportLog models
│   │   ├── urls.py
│   │   └── serializers.py
│   ├── staff_project/settings.py
│   └── manage.py
│
├── customer-service/               # Customer accounts
│   ├── app/
│   │   ├── views.py
│   │   ├── models.py               # Customer, SearchHistory
│   │   ├── urls.py
│   │   └── serializers.py
│   ├── customer_project/settings.py
│   └── manage.py
│
├── docker-compose.yml              # Docker orchestration
├── init-postgres.sql               # PostgreSQL init script
├── init-mysql.sql                  # MySQL init script
├── WORKFLOW_GUIDE.md               # Chi tiết hướng dẫn
└── README.md                       # File này
```

---

## 🐛 Troubleshooting

### Container không khởi động
```bash
docker-compose logs service-name  # Xem nguyên nhân
docker-compose restart service-name
```

### Database connection error
```bash
# Reset volumes
docker-compose down -v
docker-compose up -d
```

### Port đã được sử dụng
```bash
lsof -i :PORT
kill -9 PID
```

Xem thêm chi tiết ở [WORKFLOW_GUIDE.md](./WORKFLOW_GUIDE.md#-troubleshooting)

---

## 📊 API Endpoints Reference

### API Gateway
- `GET /` - Trang chủ
- `GET /gateway/staff/` - Giao diện staff
- `GET /gateway/customer/` - Giao diện customer
- `GET /health/` - Health check

### Laptop Service (http://localhost:8001/api)
- `GET /laptops/` - Liệt kê laptop
- `GET /laptops/{id}/` - Chi tiết laptop
- `POST /laptops/` - Tạo laptop (Admin)

### Mobile Service (http://localhost:8002/api)
- `GET /mobiles/` - Liệt kê mobile
- `GET /mobiles/{id}/` - Chi tiết mobile
- `POST /mobiles/` - Tạo mobile (Admin)

### Staff Service (http://localhost:8003/api)
- `GET /staff/` - Liệt kê staff
- `POST /import/` - Tạo import log
- `GET /import/` - Liệt kê import logs

### Customer Service (http://localhost:8004/api)
- `POST /register/` - Đăng ký
- `POST /login/` - Đăng nhập
- `GET /profile/` - Thông tin hồ sơ
- `GET /cart/` - Xem giỏ hàng
- `POST /orders/` - Tạo đơn hàng

Chi tiết hơn: xem [WORKFLOW_GUIDE.md](./WORKFLOW_GUIDE.md)

---

## 🤝 Contributing

Để contribute vào project:
1. Fork repository
2. Tạo branch mới (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Mở Pull Request

---

## 📝 License

MIT License - tự do sử dụng cho mục đích học tập & thương mại

---

## 📞 Support

Có câu hỏi? Tạo một issue trên GitHub repository này.

---

**Cập nhật:** 24/03/2026  
**Phiên bản:** 1.0.0  
**Status:** ✅ All services running - Ready for production

