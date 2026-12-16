"""Kết nối và thao tác CSDL MySQL / SQLite."""
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path

from src.model import (
    DangKyHocPhan,
    GiangVien,
    HocKy,
    HocPhan,
    LichHoc,
    LoiNghiepVu,
    LopHocPhan,
    SinhVien,
)
from src.model import (
    HoSoDiem,
    KetQuaDiem,
    TaiKhoan,
    ThanhPhanDiem,
)
from src.services.CongKetNoi import GiaoDich, KhoDangKy, KhoDiem

THU_MUC_GOC = Path(__file__).resolve().parents[2]
LUOC_DO_SQL = "\n".join(
    (THU_MUC_GOC / tep).read_text(encoding="utf-8")
    for tep in (
        "sql/schema_catalog_enrollment.sql",
        "sql/schema_grades_accounts.sql",
    )
)
CAC_BANG = set(re.findall(r"CREATE TABLE IF NOT EXISTS `?([a-z_]+)", LUOC_DO_SQL))


def chuan_hoa_ten_bang(ten):
    if not re.fullmatch(r"[a-z_][a-z_0-9]*", ten):
        raise ValueError("Định danh SQL không hợp lệ")
    return f"`{ten}`"


def _nap_cau_hinh_env():
    tep_env = THU_MUC_GOC / ".env"
    if not tep_env.is_file():
        return
    for dong in tep_env.read_text(encoding="utf-8").splitlines():
        dong = dong.strip()
        if not dong or dong.startswith("#") or "=" not in dong:
            continue
        khoa, gia_tri = dong.split("=", 1)
        os.environ.setdefault(khoa.strip(), gia_tri.strip().strip('"').strip("'"))


class KetNoiCSDL:
    """Quản lý kết nối CSDL (MySQL 8.x hoặc SQLite demo)."""

    def __init__(self, loai_csdl="sqlite", duong_dan=None):
        self.loai_csdl = loai_csdl
        self.duong_dan = Path(duong_dan or THU_MUC_GOC / "data/qlsv.db")

    def _tham_so_mysql(self, gom_database=True):
        _nap_cau_hinh_env()
        tham_so = dict(
            host=os.getenv("QLSV_MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("QLSV_MYSQL_PORT", "3306")),
            user=os.getenv("QLSV_MYSQL_USER", "qlsv"),
            password=os.getenv("QLSV_MYSQL_PASSWORD", ""),
            charset="utf8mb4",
            autocommit=False,
        )
        if gom_database:
            tham_so["database"] = os.getenv("QLSV_MYSQL_DATABASE", "qlsv")
        return tham_so

    def ket_noi(self):
        if self.loai_csdl == "mysql":
            import mysql.connector
            return mysql.connector.connect(**self._tham_so_mysql(gom_database=True))
        self.duong_dan.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.duong_dan, timeout=15, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=15000")
        return conn

    def khoi_tao(self):
        if self.loai_csdl == "mysql":
            import mysql.connector
            try:
                conn = self.ket_noi()
            except mysql.connector.Error as err:
                if err.errno != 1049:
                    raise
                ten_db = chuan_hoa_ten_bang(os.getenv("QLSV_MYSQL_DATABASE", "qlsv"))
                conn_tam = mysql.connector.connect(**self._tham_so_mysql(gom_database=False))
                try:
                    cur = conn_tam.cursor()
                    cur.execute(f"CREATE DATABASE IF NOT EXISTS {ten_db} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                    conn_tam.commit()
                    cur.close()
                finally:
                    conn_tam.close()
                conn = self.ket_noi()
        else:
            conn = self.ket_noi()
        try:
            cursor = conn.cursor()
            for cau_lenh in LUOC_DO_SQL.split(";"):
                if cau_lenh.strip():
                    cau_lenh = cau_lenh.strip()
                    if self.loai_csdl == "mysql" and "CREATE TABLE" in cau_lenh:
                        cau_lenh += " ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
                    cursor.execute(cau_lenh)
            if self.loai_csdl == "mysql":
                cursor.execute("INSERT IGNORE INTO write_lock(id) VALUES (1)")
            else:
                cursor.execute("INSERT OR IGNORE INTO write_lock(id) VALUES (1)")
            conn.commit()
            cursor.close()
        finally:
            conn.close()

    def mo_giao_dich(self, ghi=False):
        return GiaoDichSql(self, ghi)


class KhoDuLieuSql:
    def __init__(self, ket_noi, loai_csdl):
        self.ket_noi = ket_noi
        self.loai_csdl = loai_csdl

    def truy_van(self, sql, tham_so=(), lay_ket_qua=False):
        la_mysql = self.loai_csdl == "mysql"
        cursor = self.ket_noi.cursor(dictionary=True) if la_mysql else self.ket_noi.cursor()
        try:
            cursor.execute(sql.replace("?", "%s") if la_mysql else sql, tuple(tham_so))
            if lay_ket_qua:
                return [dict(dong) for dong in cursor.fetchall()]
            return cursor.rowcount
        finally:
            cursor.close()

    def _bang(self, bang):
        if bang not in CAC_BANG:
            raise ValueError(f"Bảng không hợp lệ: {bang}")
        return chuan_hoa_ten_bang(bang)

    @staticmethod
    def _dieu_kien(bo_loc):
        return (" WHERE " + " AND ".join(f"{chuan_hoa_ten_bang(k)}=?" for k in bo_loc)) if bo_loc else ""

    def tat_ca(self, bang, **bo_loc):
        return self.truy_van(
            "SELECT * FROM " + self._bang(bang) + self._dieu_kien(bo_loc),
            bo_loc.values(),
            True,
        )

    def mot(self, bang, **bo_loc):
        dong = self.tat_ca(bang, **bo_loc)
        return dong[0] if dong else None

    def yeu_cau(self, bang, **bo_loc):
        dong = self.mot(bang, **bo_loc)
        if dong is None:
            raise LoiNghiepVu(f"Không tìm thấy bản ghi {bang}: {', '.join(map(str, bo_loc.values()))}.")
        return dong

    def them(self, bang, gia_tri):
        cac_cot = ", ".join(chuan_hoa_ten_bang(k) for k in gia_tri)
        tham_so = ", ".join("?" for _ in gia_tri)
        self.truy_van(f"INSERT INTO {self._bang(bang)} ({cac_cot}) VALUES ({tham_so})", gia_tri.values())

    def cap_nhat(self, bang, gia_tri, **bo_loc):
        if not bo_loc:
            raise ValueError("Cập nhật bắt buộc phải có điều kiện lọc")
        cac_cot = ", ".join(f"{chuan_hoa_ten_bang(k)}=?" for k in gia_tri)
        return self.truy_van(
            f"UPDATE {self._bang(bang)} SET {cac_cot}" + self._dieu_kien(bo_loc),
            [*gia_tri.values(), *bo_loc.values()],
        )

    def xoa(self, bang, **bo_loc):
        if not bo_loc:
            raise ValueError("Xóa bắt buộc phải có điều kiện lọc")
        return self.truy_van(f"DELETE FROM {self._bang(bang)}" + self._dieu_kien(bo_loc), bo_loc.values())

    def luu(self, bang, khoa, gia_tri):
        if self.mot(bang, **khoa) is None:
            self.them(bang, {**khoa, **gia_tri})
        else:
            self.cap_nhat(bang, gia_tri, **khoa)

    def sinh_vien(self, ma):
        dong = self.yeu_cau("student", id=ma)
        return SinhVien(
            ma=dong["id"],
            ho_ten=self.yeu_cau("person", id=ma)["full_name"],
            ma_sinh_vien=dong["student_code"],
            ma_chuong_trinh=dong["program_id"],
            ma_khoa_hoc=dong["cohort_id"],
            trang_thai=dong["status"],
            ten_chuong_trinh=self.yeu_cau("program", id=dong["program_id"])["name"],
            ten_khoa_hoc=self.yeu_cau("cohort", id=dong["cohort_id"])["name"],
        )

    def giang_vien(self, ma):
        dong = self.yeu_cau("lecturer", id=ma)
        return GiangVien(
            ma=dong["id"],
            ho_ten=self.yeu_cau("person", id=ma)["full_name"],
            ma_giang_vien=dong["lecturer_code"],
            ma_bo_mon=dong["department_id"],
        )

    def tai_khoan(self, ten_dang_nhap):
        dong = self.mot("account", username=ten_dang_nhap)
        if not dong:
            return None
        return TaiKhoan(
            ma=dong["id"],
            ma_nguoi=dong["person_id"],
            ten_dang_nhap=dong["username"],
            mat_khau_bam=dong["password_hash"],
            da_khoa=dong["is_locked"],
        )

    def hoc_phan(self, ma):
        dong = self.yeu_cau("course", id=ma)
        tien_quyet = tuple(r["prerequisite_id"] for r in self.tat_ca("course_prerequisite", course_id=ma))
        return HocPhan(
            ma=dong["id"],
            ten=dong["name"],
            so_tin_chi=dong["credits"],
            ma_bo_mon=dong["department_id"],
            chinh_sach=dong["policy"],
            ds_tien_quyet=tien_quyet,
        )

    def hoc_ky(self, ma):
        dong = self.yeu_cau("term", id=ma)
        return HocKy(
            ma=dong["id"],
            ten=dong["name"],
            mo_dang_ky=datetime.fromisoformat(dong["enroll_from"]),
            dong_dang_ky=datetime.fromisoformat(dong["enroll_to"]),
            han_rut=datetime.fromisoformat(dong["withdraw_until"]),
            tin_chi_toi_da=dong["max_credits"],
        )

    def lop_hoc_phan(self, ma):
        dong = self.yeu_cau("section", id=ma)
        ca_hoc = tuple(
            LichHoc(r["weekday"], r["start_min"], r["end_min"], r["room"])
            for r in self.tat_ca("time_slot", section_id=ma)
        )
        return LopHocPhan(
            ma=dong["id"],
            ma_giang_vien=dong["lecturer_id"],
            ma_hoc_phan=dong["course_id"],
            ma_hoc_ky=dong["term_id"],
            suc_chua=dong["capacity"],
            lich_hoc=ca_hoc,
            da_cong_bo=dong["published"],
            da_de_nghi_cong_bo=dong["publish_requested"],
        )

    def thanh_phan_diem(self, ma_lop):
        return [
            ThanhPhanDiem(
                ma=r["id"],
                ma_lop=r["section_id"],
                ten=r["name"],
                trong_so=r["weight"],
                diem_toi_da=r["max_score"],
            )
            for r in self.tat_ca("assessment_component", section_id=ma_lop)
        ]

    def dang_ky_hoc_phan(self, ma):
        dong = self.yeu_cau("enrollment", id=ma)
        return DangKyHocPhan(
            ma=dong["id"],
            ma_sinh_vien=dong["student_id"],
            ma_lop=dong["section_id"],
            trang_thai=dong["status"],
            thoi_diem_dang_ky=datetime.fromisoformat(dong["enrolled_at"]),
        )


class KhoDangKySql(KhoDangKy):
    def __init__(self, kho):
        self.kho = kho

    def dem_dang_hoc(self, ma_lop):
        return len(self.kho.tat_ca("enrollment", section_id=ma_lop, status="ACTIVE"))

    def luu(self, dang_ky):
        self.kho.luu(
            "enrollment",
            {"id": dang_ky.ma},
            {
                "student_id": dang_ky.ma_sinh_vien,
                "section_id": dang_ky.ma_lop,
                "status": dang_ky.trang_thai.value,
                "enrolled_at": dang_ky.thoi_diem_dang_ky.isoformat(),
                "active_key": 1 if dang_ky.trang_thai.value == "ACTIVE" else None,
            },
        )


class KhoDiemSql(KhoDiem):
    def __init__(self, kho):
        self.kho = kho

    def lay(self, ma_dang_ky):
        dong = self.kho.mot("grade_record", enrollment_id=ma_dang_ky)
        if dong is None:
            return HoSoDiem(ma_dang_ky)
        diem_tp = {
            r["component_id"]: r["score"]
            for r in self.kho.tat_ca("grade_score", enrollment_id=ma_dang_ky)
        }
        ket_qua = (
            KetQuaDiem(bool(dong["is_pass"]), dong["grade_point"], dong["total"])
            if dong["published"]
            else None
        )
        return HoSoDiem(ma_dang_ky, diem_tp, ket_qua, dong["published"])

    def luu(self, ho_so):
        ket_qua = ho_so.ket_qua
        self.kho.luu(
            "grade_record",
            {"enrollment_id": ho_so.ma_dang_ky},
            {
                "published": int(ho_so.da_cong_bo),
                "grade_point": ket_qua.diem_he_4 if ket_qua else None,
                "total": ket_qua.tong_diem if ket_qua else None,
                "is_pass": int(ket_qua.dat) if ket_qua else None,
            },
        )
        for ma_thanh_phan, diem in ho_so.diem_thanh_phan.items():
            self.kho.luu(
                "grade_score",
                {"enrollment_id": ho_so.ma_dang_ky, "component_id": ma_thanh_phan},
                {"score": diem},
            )


class GiaoDichSql(GiaoDich):
    def __init__(self, csdl, ghi):
        self.csdl = csdl
        self.ghi = ghi

    def __enter__(self):
        self.ket_noi = self.csdl.ket_noi()
        self.kho = KhoDuLieuSql(self.ket_noi, self.csdl.loai_csdl)
        self.dang_ky = KhoDangKySql(self.kho)
        self.diem = KhoDiemSql(self.kho)
        try:
            if self.ghi:
                self.bat_dau_ghi()
            elif self.csdl.loai_csdl == "mysql":
                self.ket_noi.start_transaction()
            else:
                self.ket_noi.execute("BEGIN")
        except Exception:
            self.ket_noi.close()
            raise
        return self

    def bat_dau_ghi(self):
        if self.csdl.loai_csdl == "mysql":
            self.ket_noi.start_transaction(isolation_level="READ COMMITTED")
            self.kho.truy_van("SELECT id FROM write_lock WHERE id=1 FOR UPDATE", lay_ket_qua=True)
        else:
            self.ket_noi.execute("BEGIN IMMEDIATE")

    def xac_nhan(self):
        self.ket_noi.commit()

    def hoan_tac(self):
        self.ket_noi.rollback()

    def __exit__(self, exc_type, exc, tb):
        try:
            if exc_type:
                self.hoan_tac()
            else:
                try:
                    self.xac_nhan()
                except Exception:
                    self.hoan_tac()
                    raise
        finally:
            self.ket_noi.close()
