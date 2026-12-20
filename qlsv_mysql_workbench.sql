-- ============================================================================
-- HỆ THỐNG QUẢN LÝ SINH VIÊN (MySQL 8.x)
-- Tệp SQL gộp duy nhất để chạy trực tiếp trong MySQL Workbench
-- Tổng hợp từ:
--   1. PhamAnhTu/sql/create_database.sql
--   2. PhamAnhTu/sql/schema_catalog_enrollment.sql
--   3. NguyenTrungHieu/sql/schema_grades_accounts.sql
-- ============================================================================

CREATE DATABASE IF NOT EXISTS `qlsv`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `qlsv`;

-- (Tùy chọn) Tạo tài khoản ứng dụng riêng thay vì dùng root:
-- CREATE USER IF NOT EXISTS 'qlsv'@'localhost' IDENTIFIED BY 'THAY_BANG_MAT_KHAU_RIENG';
-- GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES ON `qlsv`.* TO 'qlsv'@'localhost';
-- FLUSH PRIVILEGES;

-- ============================================================================
-- PHẦN 1: TỔ CHỨC, DANH MỤC, HỒ SƠ & ĐĂNG KÝ HỌC PHẦN
-- ============================================================================

CREATE TABLE IF NOT EXISTS `write_lock` (
  `id` INTEGER PRIMARY KEY
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO `write_lock` (`id`) VALUES (1);

CREATE TABLE IF NOT EXISTS `faculty` (
  `id` VARCHAR(64) PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `department` (
  `id` VARCHAR(64) PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `faculty_id` VARCHAR(64) NOT NULL,
  FOREIGN KEY (`faculty_id`) REFERENCES `faculty` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `program` (
  `id` VARCHAR(64) PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `department_id` VARCHAR(64) NOT NULL,
  FOREIGN KEY (`department_id`) REFERENCES `department` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `cohort` (
  `id` VARCHAR(64) PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `entry_year` INTEGER NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `person` (
  `id` VARCHAR(64) PRIMARY KEY,
  `full_name` VARCHAR(200) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `student` (
  `id` VARCHAR(64) PRIMARY KEY,
  `student_code` VARCHAR(64) NOT NULL UNIQUE CHECK (TRIM(`student_code`) <> ''),
  `program_id` VARCHAR(64) NOT NULL,
  `cohort_id` VARCHAR(64) NOT NULL,
  `status` VARCHAR(20) NOT NULL,
  FOREIGN KEY (`id`) REFERENCES `person` (`id`),
  FOREIGN KEY (`program_id`) REFERENCES `program` (`id`),
  FOREIGN KEY (`cohort_id`) REFERENCES `cohort` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `lecturer` (
  `id` VARCHAR(64) PRIMARY KEY,
  `lecturer_code` VARCHAR(64) NOT NULL UNIQUE,
  `department_id` VARCHAR(64) NOT NULL,
  FOREIGN KEY (`id`) REFERENCES `person` (`id`),
  FOREIGN KEY (`department_id`) REFERENCES `department` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `course` (
  `id` VARCHAR(64) PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `credits` INTEGER NOT NULL CHECK (`credits` > 0),
  `department_id` VARCHAR(64) NOT NULL,
  `policy` VARCHAR(20) NOT NULL,
  FOREIGN KEY (`department_id`) REFERENCES `department` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `curriculum_course` (
  `program_id` VARCHAR(64) NOT NULL,
  `course_id` VARCHAR(64) NOT NULL,
  `is_required` INTEGER NOT NULL,
  PRIMARY KEY (`program_id`, `course_id`),
  FOREIGN KEY (`program_id`) REFERENCES `program` (`id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `course_prerequisite` (
  `course_id` VARCHAR(64) NOT NULL,
  `prerequisite_id` VARCHAR(64) NOT NULL,
  PRIMARY KEY (`course_id`, `prerequisite_id`),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`id`),
  FOREIGN KEY (`prerequisite_id`) REFERENCES `course` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `term` (
  `id` VARCHAR(64) PRIMARY KEY,
  `name` VARCHAR(200) NOT NULL,
  `enroll_from` VARCHAR(32) NOT NULL,
  `enroll_to` VARCHAR(32) NOT NULL,
  `withdraw_until` VARCHAR(32) NOT NULL,
  `max_credits` INTEGER NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `section` (
  `id` VARCHAR(64) PRIMARY KEY,
  `course_id` VARCHAR(64) NOT NULL,
  `term_id` VARCHAR(64) NOT NULL,
  `lecturer_id` VARCHAR(64) NOT NULL,
  `capacity` INTEGER NOT NULL CHECK (`capacity` > 0),
  `published` INTEGER NOT NULL DEFAULT 0,
  `publish_requested` INTEGER NOT NULL DEFAULT 0,
  `published_at` VARCHAR(32),
  FOREIGN KEY (`course_id`) REFERENCES `course` (`id`),
  FOREIGN KEY (`term_id`) REFERENCES `term` (`id`),
  FOREIGN KEY (`lecturer_id`) REFERENCES `lecturer` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `time_slot` (
  `id` VARCHAR(64) PRIMARY KEY,
  `section_id` VARCHAR(64) NOT NULL,
  `weekday` INTEGER NOT NULL,
  `start_min` INTEGER NOT NULL,
  `end_min` INTEGER NOT NULL,
  `room` VARCHAR(100) NOT NULL,
  FOREIGN KEY (`section_id`) REFERENCES `section` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `enrollment` (
  `id` VARCHAR(64) PRIMARY KEY,
  `student_id` VARCHAR(64) NOT NULL,
  `section_id` VARCHAR(64) NOT NULL,
  `status` VARCHAR(20) NOT NULL,
  `enrolled_at` VARCHAR(32) NOT NULL,
  `active_key` INTEGER,
  CONSTRAINT `uq_active_enrollment` UNIQUE (`student_id`, `section_id`, `active_key`),
  CHECK (
    (`status` = 'ACTIVE' AND `active_key` IS NOT NULL AND `active_key` = 1)
    OR (`status` = 'WITHDRAWN' AND `active_key` IS NULL)
  ),
  FOREIGN KEY (`student_id`) REFERENCES `student` (`id`),
  FOREIGN KEY (`section_id`) REFERENCES `section` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- PHẦN 2: ĐIỂM SỐ, TÀI KHOẢN, PHÂN QUYỀN, NHẬT KÝ & THÔNG BÁO
-- ============================================================================

CREATE TABLE IF NOT EXISTS `assessment_component` (
  `id` VARCHAR(64) PRIMARY KEY,
  `section_id` VARCHAR(64) NOT NULL,
  `name` VARCHAR(120) NOT NULL,
  `weight` DOUBLE NOT NULL CHECK (`weight` >= 0),
  `max_score` DOUBLE NOT NULL CHECK (`max_score` > 0),
  FOREIGN KEY (`section_id`) REFERENCES `section` (`id`),
  UNIQUE (`section_id`, `name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `grade_record` (
  `enrollment_id` VARCHAR(64) PRIMARY KEY,
  `published` INTEGER NOT NULL DEFAULT 0,
  `grade_point` DOUBLE,
  `total` DOUBLE,
  `is_pass` INTEGER,
  FOREIGN KEY (`enrollment_id`) REFERENCES `enrollment` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `grade_score` (
  `enrollment_id` VARCHAR(64) NOT NULL,
  `component_id` VARCHAR(64) NOT NULL,
  `score` DOUBLE NOT NULL CHECK (`score` >= 0),
  PRIMARY KEY (`enrollment_id`, `component_id`),
  FOREIGN KEY (`enrollment_id`) REFERENCES `grade_record` (`enrollment_id`),
  FOREIGN KEY (`component_id`) REFERENCES `assessment_component` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `account` (
  `id` VARCHAR(64) PRIMARY KEY,
  `person_id` VARCHAR(64) NOT NULL,
  `username` VARCHAR(64) NOT NULL UNIQUE,
  `password_hash` VARCHAR(255) NOT NULL,
  `is_locked` INTEGER NOT NULL DEFAULT 0,
  FOREIGN KEY (`person_id`) REFERENCES `person` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `role` (
  `id` VARCHAR(64) PRIMARY KEY,
  `name` VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `permission` (
  `id` VARCHAR(64) PRIMARY KEY,
  `code` VARCHAR(80) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `role_permission` (
  `role_id` VARCHAR(64) NOT NULL,
  `permission_id` VARCHAR(64) NOT NULL,
  PRIMARY KEY (`role_id`, `permission_id`),
  FOREIGN KEY (`role_id`) REFERENCES `role` (`id`),
  FOREIGN KEY (`permission_id`) REFERENCES `permission` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `account_role` (
  `account_id` VARCHAR(64) NOT NULL,
  `role_id` VARCHAR(64) NOT NULL,
  `scope` VARCHAR(128) NOT NULL,
  PRIMARY KEY (`account_id`, `role_id`, `scope`),
  FOREIGN KEY (`account_id`) REFERENCES `account` (`id`),
  FOREIGN KEY (`role_id`) REFERENCES `role` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `audit_log` (
  `id` VARCHAR(64) PRIMARY KEY,
  `actor_id` VARCHAR(64) NOT NULL,
  `action` VARCHAR(80) NOT NULL,
  `target_type` VARCHAR(80) NOT NULL,
  `target_id` VARCHAR(64) NOT NULL,
  `occurred_at` VARCHAR(32) NOT NULL,
  `detail` TEXT NOT NULL,
  FOREIGN KEY (`actor_id`) REFERENCES `account` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `notification` (
  `id` VARCHAR(64) PRIMARY KEY,
  `student_id` VARCHAR(64) NOT NULL,
  `message` TEXT NOT NULL,
  `created_at` VARCHAR(32) NOT NULL,
  FOREIGN KEY (`student_id`) REFERENCES `student` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `academic_progress` (
  `student_id` VARCHAR(64) PRIMARY KEY,
  `gpa` DOUBLE,
  `earned_credits` INTEGER NOT NULL,
  `updated_at` VARCHAR(32) NOT NULL,
  FOREIGN KEY (`student_id`) REFERENCES `student` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Hộp sự kiện bền vững, xóa sau khi Observer xử lý thành công.
CREATE TABLE IF NOT EXISTS `pending_grade_event` (
  `section_id` VARCHAR(64) PRIMARY KEY,
  `published_at` VARCHAR(32) NOT NULL,
  FOREIGN KEY (`section_id`) REFERENCES `section` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
