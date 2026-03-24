-- Create user and grant privileges
CREATE USER IF NOT EXISTS 'ecommerce_user'@'%' IDENTIFIED BY 'ecommerce_pass';

-- Create databases
CREATE DATABASE IF NOT EXISTS staff_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS customer_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Grant all privileges
GRANT ALL PRIVILEGES ON staff_db.* TO 'ecommerce_user'@'%';
GRANT ALL PRIVILEGES ON customer_db.* TO 'ecommerce_user'@'%';
GRANT ALL PRIVILEGES ON staff_db.* TO 'root'@'%';
GRANT ALL PRIVILEGES ON customer_db.* TO 'root'@'%';

FLUSH PRIVILEGES;
