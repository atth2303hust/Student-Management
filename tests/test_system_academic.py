"""Kiểm thử các UC hồ sơ, tra cứu lớp, đăng ký/rút lớp, danh mục và báo cáo."""
import concurrent.futures
import sqlite3
import threading
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from src.database import KhoDangKySql
from src.model import LichHoc, LoiNghiepVu, LopHocPhan, SinhVien
from tests.support import SystemFixture


class AcademicSystemTest(SystemFixture, unittest.TestCase):
    def test_uc02_ho_so_va_br01(self):
        self.assertEqual(self.ung_dung.sinh_vien.xem_ho_so(self.sv, "SV01")["student_code"], "202400001")
        self.kiem_tra_loi("BR12", self.ung_dung.sinh_vien.xem_ho_so, self.sv, "SV02")
        self.kiem_tra_loi("BR01", self.ung_dung.sinh_vien.cap_nhat_ho_so, self.dt, "SV01", {"student_code": "202400002"})
        self.ung_dung.sinh_vien.cap_nhat_ho_so(self.dt, "SV01", {"full_name": "Sinh viên thử nghiệm"})
        self.assertEqual(self.ung_dung.sinh_vien.xem_ho_so(self.sv, "SV01")["full_name"], "Sinh viên thử nghiệm")
        self.kiem_tra_loi("BR12", self.ung_dung.sinh_vien.cap_nhat_ho_so, self.sv, "SV01", {"full_name": "Không hợp lệ"})

    def test_uc03_tra_cuu_lop(self):
        dong = self.ung_dung.lop_hoc_phan.tim_lop_hoc_phan(self.sv, "HK_HIENTAI", {"search": "MI202"})
        self.assertEqual(len(dong), 1)
        self.assertEqual(dong[0]["seats"], 1)
        self.assertEqual(self.ung_dung.lop_hoc_phan.tim_lop_hoc_phan(self.sv, "HK_HIENTAI", {"search": "xyz"}), [])

    def test_uc04_br02(self):
        self.kiem_tra_loi("BR02", self.dang_ky_lop, self.sv, "10101")
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            gd.kho.cap_nhat(
                "term",
                {
                    "withdraw_until": (datetime.now() - timedelta(days=1)).isoformat(),
                    "enroll_to": (datetime.now() - timedelta(days=2)).isoformat(),
                },
                id="HK_HIENTAI",
            )
        self.kiem_tra_loi("BR02", self.ung_dung.dang_ky.xu_ly_yeu_cau, self.sv, "withdraw", "E002")

    def test_uc04_br03_va_br05(self):
        self.kiem_tra_loi("BR03", self.dang_ky_lop, self.sv2, "30501")
        self.dang_ky_lop(self.sv, "30501")
        self.kiem_tra_loi("BR05", self.dang_ky_lop, self.sv, "30501")

    def test_uc04_br04_tranh_cho_cuoi(self):
        rao_chan = threading.Barrier(2)

        def thu_dang_ky(phien):
            rao_chan.wait()
            try:
                self.dang_ky_lop(phien, "40001")
                return "OK"
            except LoiNghiepVu as exc:
                return str(exc)

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            ket_qua = list(executor.map(thu_dang_ky, [self.sv, self.sv2]))
        self.assertEqual(ket_qua.count("OK"), 1)
        self.assertTrue(any("BR04" in r for r in ket_qua))
        with self.csdl.mo_giao_dich() as gd:
            self.assertEqual(gd.dang_ky.dem_dang_hoc("40001"), 1)

    def test_uc04_br06_br07_br08(self):
        self.kiem_tra_loi("BR06", self.dang_ky_lop, self.sv, "10102")
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            gd.kho.cap_nhat("term", {"max_credits": 3}, id="HK_HIENTAI")
        self.kiem_tra_loi("BR07", self.dang_ky_lop, self.sv, "30101")
        self.ung_dung.sinh_vien.cap_nhat_ho_so(self.dt, "SV01", {"status": "SUSPENDED"})
        self.kiem_tra_loi("BR08", self.dang_ky_lop, self.sv, "30101")

    def test_uc04_rut_va_dang_ky_lai(self):
        self.kiem_tra_loi("BR12", self.ung_dung.dang_ky.xu_ly_yeu_cau, self.sv2, "withdraw", "E002")
        self.ung_dung.dang_ky.xu_ly_yeu_cau(self.sv, "withdraw", "E002")
        dk = self.dang_ky_lop(self.sv, "20201")
        self.assertNotEqual(dk.ma, "E002")

    def test_uc08_danh_muc_va_br10(self):
        self.ung_dung.danh_muc.cap_nhat_danh_muc(
            self.dt,
            "course",
            dict(id="NEW", name="Kiểm thử phần mềm", credits=3, department_id="CS", policy="REGULAR", prerequisite_ids=("MI101",)),
        )
        cau_hinh = dict(
            id="NEW01",
            lecturer_id="GV01",
            capacity=20,
            schedule=[LichHoc(6, 480, 600, "D3-205")],
            components=[("GK", 0.4, 10)],
        )
        self.kiem_tra_loi("BR10", self.ung_dung.danh_muc.mo_lop_hoc_phan, self.dt, "NEW", "HK_HIENTAI", cau_hinh)
        cau_hinh["components"].append(("CK", 0.6, 10))
        self.ung_dung.danh_muc.mo_lop_hoc_phan(self.dt, "NEW", "HK_HIENTAI", cau_hinh)
        self.assertEqual(len(self.ung_dung.lop_hoc_phan.tim_lop_hoc_phan(self.sv, bo_loc={"search": "NEW"})), 1)
        cau_hinh["id"] = "NEW02"
        self.kiem_tra_loi("xung đột", self.ung_dung.danh_muc.mo_lop_hoc_phan, self.dt, "NEW", "HK_HIENTAI", cau_hinh)

    def test_uc09_bao_cao_csv_va_pham_vi(self):
        gioi_han = self.dang_nhap("daotao_fit")
        self.kiem_tra_loi("BR12", self.ung_dung.bao_cao.lay_du_lieu, gioi_han, {"faculty_id": "FEE"})
        _, cac_dong = self.ung_dung.bao_cao.lay_du_lieu(gioi_han, {})
        self.assertTrue(cac_dong)
        self.assertTrue(all(r[3] == "FIT" for r in cac_dong))
        thu_muc = Path(self.temp.name)
        csv = self.ung_dung.bao_cao.yeu_cau_xuat(self.dt, {}, "csv", thu_muc / "report.csv")
        self.assertIn("Học phần", csv.read_text(encoding="utf-8-sig"))
        self.kiem_tra_loi("Định dạng", self.ung_dung.bao_cao.yeu_cau_xuat, self.dt, {}, "xlsx", thu_muc / "x.xlsx")

    def test_tao_ho_so_giang_vien_va_tai_khoan(self):
        sv = self.ung_dung.sinh_vien.them_sinh_vien(
            self.dt,
            dict(student_code="TEST100", full_name="Sinh viên mới", program_id="MI", cohort_id="K69", status="ACTIVE"),
        )
        gv = self.ung_dung.danh_muc.them_giang_vien(self.dt, "GV100", "Giảng viên mới", "CS")
        ma_tk = self.ung_dung.tai_khoan.tao_tai_khoan(self.admin, sv.ma, "svnew", "NewTest@123")
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, ma_tk, "STUDENT", "self", True)
        phien = self.ung_dung.xac_thuc.dang_nhap("svnew", "NewTest@123")
        self.assertEqual(self.ung_dung.sinh_vien.xem_ho_so(phien, sv.ma)["student_code"], "TEST100")
        self.assertTrue(any(x.ma == gv.ma for x in self.ung_dung.danh_muc.danh_sach_giang_vien(self.dt)))

    def test_gioi_han_khoa(self):
        gioi_han = self.dang_nhap("daotao_fit")
        self.kiem_tra_loi("BR12", self.ung_dung.sinh_vien.xem_ho_so, gioi_han, "SV03")
        self.kiem_tra_loi("BR12", self.ung_dung.diem.lay_so_diem, gioi_han, "10102")
        self.assertTrue(all(r["faculty_id"] == "FIT" for r in self.ung_dung.lop_hoc_phan.tim_lop_hoc_phan(gioi_han)))
        self.kiem_tra_loi("BR12", self.ung_dung.sinh_vien.cap_nhat_ho_so, gioi_han, "SV01", {"program_id": "EL"})

    def test_kieu_tra_ve_domain(self):
        ho_so = self.ung_dung.sinh_vien.dich_vu.xem_ho_so(self.sv, "SV01")
        self.assertIsInstance(ho_so, SinhVien)
        self.assertEqual(ho_so.ten_chuong_trinh, "Toán – Tin")
        ds_lop = self.ung_dung.lop_hoc_phan.dich_vu.tim_lop_hoc_phan(self.sv, bo_loc={"search": "MI202"})
        self.assertIsInstance(ds_lop[0], LopHocPhan)
        self.assertEqual(ds_lop[0].cho_con_lai, 1)
        with self.assertRaises(AttributeError):
            ds_lop[0].suc_chua = 100
        self.kiem_tra_loi("BR01", self.ung_dung.sinh_vien.cap_nhat_ho_so, self.dt, "SV01", {"student_code": "  "})

    def test_uc08_trung_ma_va_cap_nhat(self):
        du_lieu = dict(id="NEW", name="Học phần mới", credits=3, department_id="CS", policy="REGULAR", prerequisite_ids=())
        self.ung_dung.danh_muc.cap_nhat_danh_muc(self.dt, "course", du_lieu, tao_moi=True)
        self.kiem_tra_loi(
            "đã tồn tại",
            lambda: self.ung_dung.danh_muc.cap_nhat_danh_muc(self.dt, "course", {**du_lieu, "name": "Tên khác"}, tao_moi=True),
        )
        with self.csdl.mo_giao_dich() as gd:
            self.assertEqual(gd.kho.hoc_phan("NEW").ten, "Học phần mới")
        self.ung_dung.danh_muc.cap_nhat_danh_muc(self.dt, "course", {**du_lieu, "name": "Tên khác"}, tao_moi=False)
        with self.csdl.mo_giao_dich() as gd:
            self.assertEqual(gd.kho.hoc_phan("NEW").ten, "Tên khác")
        self.kiem_tra_loi(
            "Không tìm thấy",
            lambda: self.ung_dung.danh_muc.cap_nhat_danh_muc(self.dt, "course", {**du_lieu, "id": "MISSING"}, tao_moi=False),
        )

    def test_uc04_hoan_tac_va_gioi_han_tin_chi(self):
        goc = KhoDangKySql.luu

        def loi_sau_luu(kho, dang_ky):
            goc(kho, dang_ky)
            raise RuntimeError("Simulated enrollment write failure")

        with patch.object(KhoDangKySql, "luu", loi_sau_luu):
            with self.assertRaisesRegex(RuntimeError, "Simulated"):
                self.dang_ky_lop(self.sv, "30101")
        with self.csdl.mo_giao_dich() as gd:
            self.assertEqual(gd.dang_ky.dem_dang_hoc("30101"), 0)
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            gd.kho.cap_nhat("term", {"max_credits": 6}, id="HK_HIENTAI")
        dk = self.dang_ky_lop(self.sv, "30101")
        with patch.object(KhoDangKySql, "luu", loi_sau_luu):
            with self.assertRaisesRegex(RuntimeError, "Simulated"):
                self.ung_dung.dang_ky.xu_ly_yeu_cau(self.sv, "withdraw", dk.ma)
        with self.csdl.mo_giao_dich() as gd:
            self.assertEqual(gd.dang_ky.dem_dang_hoc("30101"), 1)

    def test_uc09_loi_ghi_tep_va_loc(self):
        _, cac_dong = self.ung_dung.bao_cao.lay_du_lieu(self.dt, {"section_id": "20201", "term_id": "HK_HIENTAI"})
        self.assertEqual(len(cac_dong), 1)
        self.assertEqual(cac_dong[0][0], "20201")
        with self.assertRaises(OSError):
            self.ung_dung.bao_cao.yeu_cau_xuat(self.dt, {}, "csv", Path(self.temp.name) / "not-a-folder" / "report.csv")

    def test_csdl_tu_choi_active_thieu_active_key(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with self.csdl.mo_giao_dich(ghi=True) as gd:
                gd.kho.them(
                    "enrollment",
                    dict(id="BAD", student_id="SV01", section_id="20201", status="ACTIVE", enrolled_at=datetime.now().isoformat(), active_key=None),
                )
