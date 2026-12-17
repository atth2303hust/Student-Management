"""Kiểm thử chức năng tự đăng ký tài khoản sinh viên mới."""
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from src.database import KhoDuLieuSql
from src.model import LoiNghiepVu
from tests.support import SystemFixture
from src.main import khoi_tao_ung_dung
from src.services.BaoMat import QUYEN_MAC_DINH, kiem_tra_mat_khau


class RegistrationTest(SystemFixture, unittest.TestCase):
    def dang_ky(self, **thay_doi):
        truong = dict(
            ho_ten="Sinh viên mới",
            ma_sinh_vien="202499999",
            ma_chuong_trinh="MI",
            ma_khoa_hoc="K69",
            ten_dang_nhap="sv_new",
            mat_khau="NewPass@123",
            xac_nhan_mat_khau="NewPass@123",
        )
        return self.ung_dung.xac_thuc.dang_ky(**(truong | thay_doi))

    def test_tat_tu_dang_ky(self):
        ud = khoi_tao_ung_dung(self.csdl, cho_phep_tu_dang_ky=False)
        self.assertFalse(ud.xac_thuc.cho_phep_tu_dang_ky)
        self.kiem_tra_loi("chưa được bật", ud.xac_thuc.lua_chon_dang_ky)
        with self.assertRaisesRegex(LoiNghiepVu, "chưa được bật"):
            ud.xac_thuc.dang_ky("Test", "12345", "MI", "K69", "sv_new", "NewPass@123", "NewPass@123")
        ud.xac_thuc.dang_nhap("sv01", "Demo@123")

    def test_giao_dien_login_va_register_dialog(self):
        from src.view.LoginFrame import LoginFrame

        ud = SimpleNamespace(cua_so=MagicMock(), xoa_man_hinh=lambda: None, loai_csdl="SQLite · Demo", bo_dieu_khien=self.ung_dung, bao_ve=lambda fn: fn)
        man_hinh = LoginFrame(ud)
        mod_login = "src.view.LoginFrame"
        mod_reg = "src.view.RegisterDialog"
        with patch(f"{mod_login}.tk.Frame"), patch(f"{mod_login}.ttk.Entry"), \
             patch(f"{mod_login}.ttk.Button") as nut, patch(f"{mod_login}.tao_nhan") as nhan, \
             patch(f"{mod_reg}.FormModal") as form, patch(f"{mod_reg}.messagebox.showinfo") as info:
            man_hinh.hien_thi()
            hien_thi = [c.args[1] for c in nhan.call_args_list]
            self.assertFalse(any("HUST" in t for t in hien_thi))
            nut_dk = next(c for c in nut.call_args_list if c.kwargs["text"] == "Đăng ký tài khoản")
            nut_dk.kwargs["command"]()
            args, kwargs = form.call_args
            self.assertEqual(kwargs["nhan_nut"], "Đăng ký")
            self.assertEqual(set(kwargs["truong_mat"]), {"password", "confirm_password"})
            ct = next(x for x in kwargs["lua_chon"]["program_id"] if x.startswith("MI —"))
            khoa = next(x for x in kwargs["lua_chon"]["cohort_id"] if x.startswith("K69 —"))
            gui_form = args[3]
            gui_form(dict(full_name="Sinh viên mới", student_code="202499999", program_id=ct, cohort_id=khoa,
                          username="sv_new", password="NewPass@123", confirm_password="NewPass@123"))
            info.assert_called_once()
            man_hinh.o_tai_khoan.insert.assert_called_with(0, "sv_new")
            self.ung_dung.xac_thuc.dang_nhap("sv_new", "NewPass@123")

    def test_lua_chon_dang_ky(self):
        lua_chon = self.ung_dung.xac_thuc.lua_chon_dang_ky()
        self.assertEqual(set(lua_chon), {"program", "cohort"})
        self.assertIn({"id": "MI", "name": "Toán – Tin"}, lua_chon["program"])
        self.assertIn({"id": "K69", "name": "Khóa 69"}, lua_chon["cohort"])

    def test_dang_ky_dang_nhap_va_pham_vi_self(self):
        ten = self.dang_ky(ten_dang_nhap=" SV_New ")
        self.assertEqual(ten, "sv_new")
        ud = khoi_tao_ung_dung(self.csdl)
        phien = ud.xac_thuc.dang_nhap("SV_NEW", "NewPass@123")
        self.assertEqual(phien.ho_ten, "Sinh viên mới")
        self.assertEqual(ud.xac_thuc.lay_quyen(phien), {p: {"self"} for p in QUYEN_MAC_DINH["STUDENT"]})
        ho_so = ud.sinh_vien.xem_ho_so(phien, phien.ma_nguoi)
        self.assertEqual(ho_so["student_code"], "202499999")
        self.assertEqual(ho_so["program_id"], "MI")
        self.assertEqual(ho_so["cohort_id"], "K69")
        self.assertEqual(len(ud.sinh_vien.danh_sach_sinh_vien(phien)), 1)
        self.kiem_tra_loi("BR12", ud.sinh_vien.xem_ho_so, phien, "SV01")
        self.kiem_tra_loi("BR12", ud.tai_khoan.danh_sach_tai_khoan, phien)
        self.kiem_tra_loi("BR12", ud.diem.lay_so_diem, phien, "20201")
        self.assertEqual(ud.bang_diem.xem_bang_diem(phien, phien.ma_nguoi).cac_dong, ())
        with self.csdl.mo_giao_dich() as gd:
            tk = gd.kho.yeu_cau("account", id=phien.ma_tai_khoan)
            self.assertNotEqual(tk["password_hash"], "NewPass@123")
            self.assertTrue(kiem_tra_mat_khau("NewPass@123", tk["password_hash"]))
            self.assertEqual(
                gd.kho.yeu_cau("audit_log", actor_id=phien.ma_tai_khoan, action="REGISTER_ACCOUNT")["target_id"],
                phien.ma_tai_khoan,
            )

    def test_trung_ten_dang_nhap_va_mssv(self):
        self.dang_ky()
        for thay_doi, loi in (
            ({"ten_dang_nhap": "SV_NEW", "ma_sinh_vien": "202499998"}, "Tên đăng nhập đã tồn tại"),
            ({"ten_dang_nhap": "admin", "ma_sinh_vien": "202499998"}, "Tên đăng nhập đã tồn tại"),
            ({"ten_dang_nhap": "different"}, "Mã sinh viên đã tồn tại"),
            ({"ten_dang_nhap": "different", "ma_sinh_vien": "202400001"}, "Mã sinh viên đã tồn tại"),
        ):
            with self.subTest(thay_doi=thay_doi), self.assertRaisesRegex(LoiNghiepVu, loi):
                self.dang_ky(**thay_doi)
        with self.csdl.mo_giao_dich() as gd:
            self.assertEqual(len(gd.kho.tat_ca("student")), 4)
            self.assertEqual(len(gd.kho.tat_ca("account")), 9)

    def test_du_lieu_dang_ky_khong_hop_le(self):
        for thay_doi, loi in (
            ({"ho_ten": "  "}, "Họ tên"),
            ({"ma_sinh_vien": ""}, "Mã sinh viên"),
            ({"ten_dang_nhap": "abc xyz"}, "Tên đăng nhập"),
            ({"ten_dang_nhap": "a" * 65}, "Tên đăng nhập"),
            ({"mat_khau": "short", "xac_nhan_mat_khau": "short"}, "Mật khẩu"),
            ({"xac_nhan_mat_khau": "different"}, "không khớp"),
            ({"ma_chuong_trinh": "MISSING"}, "program"),
            ({"ma_khoa_hoc": "MISSING"}, "cohort"),
        ):
            with self.subTest(thay_doi=thay_doi), self.assertRaisesRegex(LoiNghiepVu, loi):
                self.dang_ky(**thay_doi)
        with self.csdl.mo_giao_dich() as gd:
            self.assertIsNone(gd.kho.mot("account", username="sv_new"))
            self.assertEqual(len(gd.kho.tat_ca("student")), 3)
            self.assertEqual(len(gd.kho.tat_ca("person")), 7)

    def test_mat_khau_giu_nguyen_khoang_trang(self):
        mk = "   abcdef  "
        self.dang_ky(mat_khau=mk, xac_nhan_mat_khau=mk)
        self.ung_dung.xac_thuc.dang_nhap("sv_new", mk)
        self.kiem_tra_loi("Tên đăng nhập", self.ung_dung.xac_thuc.dang_nhap, "sv_new", mk.strip())

    def test_hoan_tac_khi_loi_gan_quyen(self):
        goc = KhoDuLieuSql.them

        def loi_gan_quyen(kho, bang, gia_tri):
            if bang == "account_role":
                raise RuntimeError("Simulated grant failure")
            goc(kho, bang, gia_tri)

        with patch.object(KhoDuLieuSql, "them", loi_gan_quyen):
            with self.assertRaisesRegex(RuntimeError, "Simulated"):
                self.dang_ky()
        with self.csdl.mo_giao_dich() as gd:
            self.assertIsNone(gd.kho.mot("account", username="sv_new"))
            self.assertIsNone(gd.kho.mot("student", student_code="202499999"))
            self.assertEqual(len(gd.kho.tat_ca("person")), 7)
        self.dang_ky()
