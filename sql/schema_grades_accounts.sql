-- MSSV: 202418898 | Họ tên: Nguyễn Trung Hiếu
CREATE TABLE IF NOT EXISTS assessment_component (
 id VARCHAR(64) PRIMARY KEY, section_id VARCHAR(64) NOT NULL, name VARCHAR(120) NOT NULL,
 weight DOUBLE NOT NULL CHECK(weight >= 0), max_score DOUBLE NOT NULL CHECK(max_score > 0),
 FOREIGN KEY(section_id) REFERENCES section(id), UNIQUE(section_id,name)
);
CREATE TABLE IF NOT EXISTS grade_record (
 enrollment_id VARCHAR(64) PRIMARY KEY, published INTEGER NOT NULL DEFAULT 0,
 grade_point DOUBLE, total DOUBLE, is_pass INTEGER,
 FOREIGN KEY(enrollment_id) REFERENCES enrollment(id)
);
CREATE TABLE IF NOT EXISTS grade_score (
 enrollment_id VARCHAR(64) NOT NULL, component_id VARCHAR(64) NOT NULL, score DOUBLE NOT NULL CHECK(score >= 0),
 PRIMARY KEY(enrollment_id,component_id),
 FOREIGN KEY(enrollment_id) REFERENCES grade_record(enrollment_id),
 FOREIGN KEY(component_id) REFERENCES assessment_component(id)
);
CREATE TABLE IF NOT EXISTS account (
 id VARCHAR(64) PRIMARY KEY, person_id VARCHAR(64) NOT NULL, username VARCHAR(64) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL, is_locked INTEGER NOT NULL DEFAULT 0,
 FOREIGN KEY(person_id) REFERENCES person(id)
);
CREATE TABLE IF NOT EXISTS `role` (id VARCHAR(64) PRIMARY KEY, name VARCHAR(100) NOT NULL);
CREATE TABLE IF NOT EXISTS permission (id VARCHAR(64) PRIMARY KEY, code VARCHAR(80) NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS role_permission (
 role_id VARCHAR(64) NOT NULL, permission_id VARCHAR(64) NOT NULL, PRIMARY KEY(role_id,permission_id),
 FOREIGN KEY(role_id) REFERENCES `role`(id), FOREIGN KEY(permission_id) REFERENCES permission(id)
);
CREATE TABLE IF NOT EXISTS account_role (
 account_id VARCHAR(64) NOT NULL, role_id VARCHAR(64) NOT NULL, scope VARCHAR(128) NOT NULL,
 PRIMARY KEY(account_id,role_id,scope),
 FOREIGN KEY(account_id) REFERENCES account(id), FOREIGN KEY(role_id) REFERENCES `role`(id)
);
CREATE TABLE IF NOT EXISTS audit_log (
 id VARCHAR(64) PRIMARY KEY, actor_id VARCHAR(64) NOT NULL, action VARCHAR(80) NOT NULL,
 target_type VARCHAR(80) NOT NULL, target_id VARCHAR(64) NOT NULL, occurred_at VARCHAR(32) NOT NULL,
 detail TEXT NOT NULL, FOREIGN KEY(actor_id) REFERENCES account(id)
);
CREATE TABLE IF NOT EXISTS notification (
 id VARCHAR(64) PRIMARY KEY, student_id VARCHAR(64) NOT NULL, message TEXT NOT NULL,
 created_at VARCHAR(32) NOT NULL, FOREIGN KEY(student_id) REFERENCES student(id)
);
CREATE TABLE IF NOT EXISTS academic_progress (
 student_id VARCHAR(64) PRIMARY KEY, gpa DOUBLE, earned_credits INTEGER NOT NULL,
 updated_at VARCHAR(32) NOT NULL, FOREIGN KEY(student_id) REFERENCES student(id)
);
-- Hộp sự kiện bền vững, xóa sau khi Observer xử lý thành công.
CREATE TABLE IF NOT EXISTS pending_grade_event (
 section_id VARCHAR(64) PRIMARY KEY, published_at VARCHAR(32) NOT NULL,
 FOREIGN KEY(section_id) REFERENCES section(id)
);
