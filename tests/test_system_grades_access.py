"""Kiểm thử các UC xác thực, bảng điểm, nhập/công bố điểm và phân quyền."""
import unittest
from unittest.mock import patch

from src.database import KhoDiemSql
from tests.support import SystemFixture
from src.main import khoi_tao_ung_dung
from src.services.ChinhSachTinhDiem import ChinhSachThuong
from src.services.SuKienCongBoDiem import SuKienCongBoDiem


class GradesAccessSystemTest(SystemFixture, unittest.TestCase):
    def test_uc01_dang_xuat_va_khoa_tai_khoan(self):
        self.kiem_tra_loi("Tên đăng nhập", self.ung_dung.xac_thuc.dang_nhap, "sv01", "wrong")
        self.ung_dung.xac_thuc.dang_xuat(self.sv)
        self.kiem_tra_loi("Phiên", self.ung_dung.sinh_vien.xem_ho_so, self.sv, "SV01")
        self.ung_dung.tai_khoan.khoa_mo_tai_khoan(self.admin, "sv02", True)
        self.kiem_tra_loi("khóa", self.ung_dung.sinh_vien.xem_ho_so, self.sv2, "SV02")
        self.kiem_tra_loi("khóa", self.dang_nhap, "sv02")

    def test_uc05_uc06_uc07_cong_bo_va_thong_bao(self):
        self.kiem_tra_loi("BR12", self.ung_dung.diem.nhap_diem, self.dang_nhap("gv02"), "E002", "20201-GK", 8)
        self.kiem_tra_loi("BR09", self.ung_dung.diem.nhap_diem, self.gv, "E002", "20201-GK", 11)
        self.kiem_tra_loi("BR09", self.ung_dung.diem.nhap_diem, self.gv, "E002", "30101-GK", 8)
        self.ung_dung.diem.nhap_diem(self.gv, "E002", "20201-GK", 8)
        self.assertEqual(len(self.ung_dung.bang_diem.xem_bang_diem(self.sv, "SV01").cac_dong), 1)
        self.kiem_tra_loi("BR09", self.ung_dung.diem.cong_bo_diem, self.dt, "20201")
        self.luu_diem_mau()
        self.kiem_tra_loi("BR12", self.ung_dung.diem.cong_bo_diem, self.gv, "20201")
        self.ung_dung.diem.de_nghi_cong_bo(self.gv, "20201")
        self.assertEqual(self.ung_dung.diem.cong_bo_diem(self.dt, "20201"), [])
        self.kiem_tra_loi("chốt", self.ung_dung.diem.nhap_diem, self.gv, "E002", "20201-CK", 9)
        bd = self.ung_dung.bang_diem.xem_bang_diem(self.sv, "SV01")
        self.assertEqual(len(bd.cac_dong), 2)
        self.assertAlmostEqual(bd.tinh_gpa(), 4)
        self.assertEqual(bd.tin_chi_tich_luy(), 6)
        thong_bao = self.ung_dung.sinh_vien.danh_sach_thong_bao(self.sv)
        self.assertTrue(any("20201" in m["message"] for m in thong_bao))
        with self.csdl.mo_giao_dich() as gd:
            self.assertEqual(gd.kho.yeu_cau("academic_progress", student_id="SV01")["earned_credits"], 6)
            self.assertTrue(gd.kho.tat_ca("audit_log", action="PUBLISH_GRADE"))

    def test_uc07_hoan_tac_giua_lo(self):
        self.luu_diem_mau()
        goc = KhoDiemSql.luu

        def loi_ban_thu_hai(kho, ho_so):
            if ho_so.ma_dang_ky == "E003":
                raise RuntimeError("Simulated write failure")
            goc(kho, ho_so)

        with patch.object(KhoDiemSql, "luu", loi_ban_thu_hai):
            with self.assertRaisesRegex(RuntimeError, "Simulated"):
                self.ung_dung.diem.cong_bo_diem(self.dt, "20201")
        with self.csdl.mo_giao_dich() as gd:
            self.assertFalse(gd.kho.lop_hoc_phan("20201").da_cong_bo)
            self.assertFalse(gd.diem.lay("E002").da_cong_bo)
            self.assertFalse(gd.kho.tat_ca("audit_log", action="PUBLISH_GRADE"))
            self.assertIsNone(gd.kho.mot("notification", id="E002-grade"))

    def test_uc07_observer_loi_van_giu_diem(self):
        self.luu_diem_mau()
        kenh = self.ung_dung.diem.dich_vu.kenh_su_kien

        class BoXuLyLoi:
            def xu_ly(self, su_kien):
                raise RuntimeError("demo")

        kenh.dang_ky(SuKienCongBoDiem, BoXuLyLoi())
        with self.assertLogs(level="ERROR"):
            canh_bao = self.ung_dung.diem.cong_bo_diem(self.dt, "20201")
        self.assertIn("BoXuLyLoi", canh_bao)
        with self.csdl.mo_giao_dich() as gd:
            self.assertTrue(gd.diem.lay("E002").da_cong_bo)
            self.assertIsNotNone(gd.kho.mot("pending_grade_event", section_id="20201"))
        khoi_tao_ung_dung(self.csdl)
        with self.csdl.mo_giao_dich() as gd:
            self.assertIsNone(gd.kho.mot("pending_grade_event", section_id="20201"))
            self.assertEqual(len(gd.kho.tat_ca("notification", id="E002-grade")), 1)

    def test_br11_pass_fail_khong_tinh_gpa(self):
        dk = self.dang_ky_lop(self.sv, "40001")
        for hau_to in ("GK", "CK"):
            self.ung_dung.diem.nhap_diem(self.gv, dk.ma, "40001-" + hau_to, 6)
        self.ung_dung.diem.cong_bo_diem(self.dt, "40001")
        bd = self.ung_dung.bang_diem.xem_bang_diem(self.sv, "SV01")
        self.assertEqual(bd.tinh_gpa(), 4.0)
        self.assertEqual(bd.tin_chi_tich_luy(), 5)
        self.assertTrue(any(x.ket_qua.diem_he_4 is None for x in bd.cac_dong))

    def test_uc10_thu_hoi_quyen_cap_nhat_phien(self):
        self.kiem_tra_loi("BR12", self.ung_dung.diem.cong_bo_diem, self.admin, "20201")
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, "sv01", "STUDENT", "self", False)
        self.kiem_tra_loi("BR12", self.ung_dung.sinh_vien.xem_ho_so, self.sv, "SV01")
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, "sv01", "STUDENT", "self", True)
        self.ung_dung.sinh_vien.xem_ho_so(self.sv, "SV01")
        self.kiem_tra_loi("ít nhất", self.ung_dung.tai_khoan.cap_nhat_vai_tro, self.admin, "admin", "ADMIN", "all", False)
        self.assertTrue(self.ung_dung.tai_khoan.danh_sach_nhat_ky(self.admin))

    def test_uc01_du_lieu_rong_va_sai_tai_khoan(self):
        for ten, mk in (("", "Demo@123"), ("sv01", ""), ("   ", "Demo@123")):
            self.kiem_tra_loi("đầy đủ", self.ung_dung.xac_thuc.dang_nhap, ten, mk)
        self.kiem_tra_loi("Tên đăng nhập", self.ung_dung.xac_thuc.dang_nhap, "missing", "Demo@123")

    def test_uc06_diem_khong_hop_le(self):
        for diem in ("abc", None, float("nan"), float("inf"), -1, 10.5):
            self.kiem_tra_loi("BR09", self.ung_dung.diem.nhap_diem, self.gv, "E002", "20201-GK", diem)
        self.ung_dung.diem.nhap_diem(self.gv, "E002", "20201-GK", 0)
        self.ung_dung.diem.nhap_diem(self.gv, "E002", "20201-CK", 10)
        with self.csdl.mo_giao_dich() as gd:
            self.assertEqual(dict(gd.diem.lay("E002").diem_thanh_phan), {"20201-GK": 0, "20201-CK": 10})

    def test_uc07_chinh_sach_va_cong_bo_lap(self):
        cs = ChinhSachThuong()
        self.assertAlmostEqual(cs.tinh_diem({"GK": 8, "CK": 9}, {"GK": 0.4, "CK": 0.6}).tong_diem, 8.6)
        self.kiem_tra_loi("BR10", cs.tinh_diem, {"GK": 8, "CK": 9}, {"GK": 0.4, "CK": 0.5})
        self.kiem_tra_loi("BR10", cs.tinh_diem, {"GK": 8, "CK": 9}, {"GK": -0.1, "CK": 1.1})
        self.luu_diem_mau()
        self.ung_dung.diem.cong_bo_diem(self.dt, "20201")
        self.kiem_tra_loi("đã công bố", self.ung_dung.diem.cong_bo_diem, self.dt, "20201")

    def test_uc10_quyen_theo_lop(self):
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, "gv01", "LECTURER", "assigned", False)
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, "gv01", "LECTURER", "section:20201", True)
        self.kiem_tra_loi("đã được gán", self.ung_dung.tai_khoan.cap_nhat_vai_tro, self.admin, "gv01", "LECTURER", "section:20201", True)
        self.kiem_tra_loi("BR12", self.ung_dung.tai_khoan.cap_nhat_vai_tro, self.admin, "gv01", "LECTURER", "section:10102", True)
        self.ung_dung.diem.lay_so_diem(self.gv, "20201")
        self.kiem_tra_loi("BR12", self.ung_dung.diem.lay_so_diem, self.gv, "30101")
        self.assertEqual([d["id"] for d in self.ung_dung.lop_hoc_phan.tim_lop_hoc_phan(self.gv)], ["20201"])
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, "gv01", "LECTURER", "section:20201", False)
        self.kiem_tra_loi("BR12", self.ung_dung.diem.lay_so_diem, self.gv, "20201")
        self.kiem_tra_loi("Không có", self.ung_dung.tai_khoan.cap_nhat_vai_tro, self.admin, "gv01", "LECTURER", "section:20201", False)

    def test_uc10_quan_tri_gioi_han_va_nhat_ky(self):
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, "daotao_fit", "ADMIN", "faculty:FIT", True)
        gioi_han = self.dang_nhap("daotao_fit")
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(gioi_han, "gv01", "LECTURER", "section:20201", True)
        self.kiem_tra_loi("BR12", self.ung_dung.tai_khoan.cap_nhat_vai_tro, gioi_han, "gv02", "LECTURER", "section:10102", True)
        self.kiem_tra_loi("BR12", self.ung_dung.tai_khoan.cap_nhat_vai_tro, gioi_han, "gv01", "ADMIN", "all", True)
        self.kiem_tra_loi("BR12", self.ung_dung.tai_khoan.cap_nhat_vai_tro, self.sv, "sv01", "ADMIN", "all", True)
        self.kiem_tra_loi("BR12", self.ung_dung.tai_khoan.khoa_mo_tai_khoan, gioi_han, "gv02", True)
        hien_thi = self.ung_dung.tai_khoan.danh_sach_tai_khoan(gioi_han)
        self.assertNotIn("gv02", [d["id"] for d in hien_thi])
        nhat_ky = self.ung_dung.tai_khoan.danh_sach_nhat_ky(gioi_han)
        self.assertTrue(any(d["detail"] == "LECTURER@section:20201" for d in nhat_ky))
        self.assertNotIn("section:10102", self.ung_dung.tai_khoan.pham_vi_vai_tro(gioi_han))

    def test_uc07_va_uc09_can_bo_theo_lop(self):
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, "daotao_fit", "REGISTRAR", "faculty:FIT", False)
        self.ung_dung.tai_khoan.cap_nhat_vai_tro(self.admin, "daotao_fit", "REGISTRAR", "section:20201", True)
        gioi_han = self.dang_nhap("daotao_fit")
        self.luu_diem_mau()
        self.ung_dung.diem.cong_bo_diem(gioi_han, "20201")
        self.kiem_tra_loi("BR12", self.ung_dung.diem.cong_bo_diem, gioi_han, "30101")
        _, cac_dong = self.ung_dung.bao_cao.lay_du_lieu(gioi_han, {"faculty_id": "FIT", "section_id": "20201"})
        self.assertEqual([d[0] for d in cac_dong], ["20201"])
        self.kiem_tra_loi("BR12", self.ung_dung.bao_cao.lay_du_lieu, gioi_han, {"faculty_id": "FEE"})

    def test_doi_mat_khau_thanh_cong_va_ghi_nhat_ky(self):
        phien = self.ung_dung.xac_thuc.dang_nhap("sv01", "Demo@123")
        self.ung_dung.xac_thuc.doi_mat_khau(phien, "Demo@123", "NewSecure@2026", "NewSecure@2026")
        self.kiem_tra_loi("không đúng", self.ung_dung.xac_thuc.dang_nhap, "sv01", "Demo@123")
        phien_moi = self.ung_dung.xac_thuc.dang_nhap("sv01", "NewSecure@2026")
        self.assertEqual(phien_moi.ten_dang_nhap, "sv01")
        nhat_ky = self.ung_dung.tai_khoan.danh_sach_nhat_ky(self.admin)
        self.assertTrue(
            any(d["action"] == "CHANGE_PASSWORD" and d["actor_id"] == phien.ma_tai_khoan for d in nhat_ky)
        )

    def test_doi_mat_khau_tu_choi_du_lieu_khong_hop_le(self):
        phien = self.ung_dung.xac_thuc.dang_nhap("sv02", "Demo@123")
        for cu, moi, xn, loi in [
            ("SaiMatKhau", "ValidNew@123", "ValidNew@123", "không chính xác"),
            ("Demo@123", "ngan", "ngan", "8 đến 128"),
            ("Demo@123", "ValidNew@123", "KhongKhop@123", "không khớp"),
            ("Demo@123", "Demo@123", "Demo@123", "khác mật khẩu hiện tại"),
        ]:
            self.kiem_tra_loi(loi, self.ung_dung.xac_thuc.doi_mat_khau, phien, cu, moi, xn)

    def test_khoa_sap_xep_so_va_chuoi(self):
        from src.view.StyleUtil import _khoa_sap_xep
        self.assertEqual(sorted(["10", "2", "8.5", "An", "bình"], key=_khoa_sap_xep), ["2", "8.5", "10", "An", "bình"])
