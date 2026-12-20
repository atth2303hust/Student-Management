-- MSSV: 202419007 | Họ tên: Phạm Anh Tú
-- Chạy bằng tài khoản quản trị MySQL, ví dụ mysql -u root -p
CREATE DATABASE IF NOT EXISTS qlsv
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- Thay <YOUR_PASSWORD> bằng mật khẩu riêng trước khi chạy hai lệnh dưới.
-- CREATE USER 'qlsv'@'localhost' IDENTIFIED BY '<YOUR_PASSWORD>';
-- GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES ON qlsv.* TO 'qlsv'@'localhost';
-- Khi main.py khởi động, hai tệp schema của Tú và Hiếu được áp dụng tự động.
