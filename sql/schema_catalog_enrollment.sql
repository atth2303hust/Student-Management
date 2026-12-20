-- MSSV: 202419007 | Họ tên: Phạm Anh Tú
-- Cấu trúc MySQL 8.x / SQLite dùng chung, chuỗi thời gian ISO-8601.
CREATE TABLE IF NOT EXISTS write_lock (id INTEGER PRIMARY KEY);
CREATE TABLE IF NOT EXISTS faculty (
 id VARCHAR(64) PRIMARY KEY, name VARCHAR(200) NOT NULL
);
CREATE TABLE IF NOT EXISTS department (
 id VARCHAR(64) PRIMARY KEY, name VARCHAR(200) NOT NULL, faculty_id VARCHAR(64) NOT NULL,
 FOREIGN KEY(faculty_id) REFERENCES faculty(id)
);
CREATE TABLE IF NOT EXISTS program (
 id VARCHAR(64) PRIMARY KEY, name VARCHAR(200) NOT NULL, department_id VARCHAR(64) NOT NULL,
 FOREIGN KEY(department_id) REFERENCES department(id)
);
CREATE TABLE IF NOT EXISTS cohort (
 id VARCHAR(64) PRIMARY KEY, name VARCHAR(200) NOT NULL, entry_year INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS person (
 id VARCHAR(64) PRIMARY KEY, full_name VARCHAR(200) NOT NULL
);
CREATE TABLE IF NOT EXISTS student (
 id VARCHAR(64) PRIMARY KEY, student_code VARCHAR(64) NOT NULL UNIQUE CHECK(TRIM(student_code) <> ''), program_id VARCHAR(64) NOT NULL,
 cohort_id VARCHAR(64) NOT NULL, status VARCHAR(20) NOT NULL,
 FOREIGN KEY(id) REFERENCES person(id), FOREIGN KEY(program_id) REFERENCES program(id),
 FOREIGN KEY(cohort_id) REFERENCES cohort(id)
);
CREATE TABLE IF NOT EXISTS lecturer (
 id VARCHAR(64) PRIMARY KEY, lecturer_code VARCHAR(64) NOT NULL UNIQUE, department_id VARCHAR(64) NOT NULL,
 FOREIGN KEY(id) REFERENCES person(id), FOREIGN KEY(department_id) REFERENCES department(id)
);
CREATE TABLE IF NOT EXISTS course (
 id VARCHAR(64) PRIMARY KEY, name VARCHAR(200) NOT NULL, credits INTEGER NOT NULL CHECK(credits > 0),
 department_id VARCHAR(64) NOT NULL, policy VARCHAR(20) NOT NULL,
 FOREIGN KEY(department_id) REFERENCES department(id)
);
CREATE TABLE IF NOT EXISTS curriculum_course (
 program_id VARCHAR(64) NOT NULL, course_id VARCHAR(64) NOT NULL, is_required INTEGER NOT NULL,
 PRIMARY KEY(program_id,course_id), FOREIGN KEY(program_id) REFERENCES program(id),
 FOREIGN KEY(course_id) REFERENCES course(id)
);
CREATE TABLE IF NOT EXISTS course_prerequisite (
 course_id VARCHAR(64) NOT NULL, prerequisite_id VARCHAR(64) NOT NULL,
 PRIMARY KEY(course_id,prerequisite_id), FOREIGN KEY(course_id) REFERENCES course(id),
 FOREIGN KEY(prerequisite_id) REFERENCES course(id)
);
CREATE TABLE IF NOT EXISTS term (
 id VARCHAR(64) PRIMARY KEY, name VARCHAR(200) NOT NULL, enroll_from VARCHAR(32) NOT NULL,
 enroll_to VARCHAR(32) NOT NULL, withdraw_until VARCHAR(32) NOT NULL, max_credits INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS section (
 id VARCHAR(64) PRIMARY KEY, course_id VARCHAR(64) NOT NULL, term_id VARCHAR(64) NOT NULL,
 lecturer_id VARCHAR(64) NOT NULL, capacity INTEGER NOT NULL CHECK(capacity > 0),
 published INTEGER NOT NULL DEFAULT 0, publish_requested INTEGER NOT NULL DEFAULT 0,
 published_at VARCHAR(32),
 FOREIGN KEY(course_id) REFERENCES course(id), FOREIGN KEY(term_id) REFERENCES term(id),
 FOREIGN KEY(lecturer_id) REFERENCES lecturer(id)
);
CREATE TABLE IF NOT EXISTS time_slot (
 id VARCHAR(64) PRIMARY KEY, section_id VARCHAR(64) NOT NULL, weekday INTEGER NOT NULL,
 start_min INTEGER NOT NULL, end_min INTEGER NOT NULL, room VARCHAR(100) NOT NULL,
 FOREIGN KEY(section_id) REFERENCES section(id)
);
CREATE TABLE IF NOT EXISTS enrollment (
 id VARCHAR(64) PRIMARY KEY, student_id VARCHAR(64) NOT NULL, section_id VARCHAR(64) NOT NULL,
 status VARCHAR(20) NOT NULL, enrolled_at VARCHAR(32) NOT NULL, active_key INTEGER,
 CONSTRAINT uq_active_enrollment UNIQUE(student_id,section_id,active_key),
 CHECK((status='ACTIVE' AND active_key IS NOT NULL AND active_key=1) OR (status='WITHDRAWN' AND active_key IS NULL)),
 FOREIGN KEY(student_id) REFERENCES student(id), FOREIGN KEY(section_id) REFERENCES section(id)
);
