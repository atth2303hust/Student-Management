"""Màn hình đăng nhập (UC01)."""
import tkinter as tk
from tkinter import ttk

from .RegisterDialog import RegisterDialog
from .StyleUtil import KhungCoBan, MAU_MO, MAU_THANH_BEN, MAU_TRANG, tao_nhan


class LoginFrame(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        ud.xoa_man_hinh()
        nen = tk.Frame(ud.cua_so, bg=MAU_THANH_BEN)
        nen.pack(fill="both", expand=True)
        gioi_thieu = tk.Frame(nen, bg=MAU_THANH_BEN, padx=48, pady=50)
        gioi_thieu.pack(side="left", fill="both", expand=True)
        tao_nhan(gioi_thieu, "Hệ thống\nquản lý sinh viên", 34, MAU_TRANG, MAU_THANH_BEN, True, justify="left").pack(
            anchor="w", pady=(98, 0)
        )
        tao_nhan(
            gioi_thieu,
            "Hồ sơ học vụ · Đăng ký học phần\nĐiểm và bảng điểm · Báo cáo",
            15,
            "#c6dce1",
            MAU_THANH_BEN,
            justify="left",
        ).pack(anchor="w", pady=24)

        khung_phai = tk.Frame(nen, bg=MAU_TRANG, padx=48, pady=32, width=480)
        khung_phai.pack(side="right", fill="y")
        khung_phai.pack_propagate(False)
        tao_nhan(khung_phai, "Đăng nhập", 25, in_dam=True).pack(anchor="w", pady=(16, 10))
        tao_nhan(khung_phai, "Nhập tài khoản để tiếp tục.", 11, MAU_MO).pack(anchor="w", pady=(0, 20))
        tao_nhan(khung_phai, "Tên đăng nhập", 11, in_dam=True).pack(anchor="w")
        self.o_tai_khoan = o_tai_khoan = ttk.Entry(khung_phai)
        o_tai_khoan.pack(fill="x", pady=(7, 16), ipady=5)
        tao_nhan(khung_phai, "Mật khẩu", 11, in_dam=True).pack(anchor="w")
        self.o_mat_khau = o_mat_khau = ttk.Entry(khung_phai, show="•")
        o_mat_khau.pack(fill="x", pady=(7, 18), ipady=5)

        def thuc_hien_dang_nhap():
            ud.phien = ud.bo_dieu_khien.xac_thuc.dang_nhap(*self.lay_thong_tin_dang_nhap())
            ud.hien_thi_khung_chinh()

        ttk.Button(khung_phai, text="Đăng nhập", style="Accent.TButton", command=ud.bao_ve(thuc_hien_dang_nhap)).pack(
            fill="x", ipady=5
        )
        if ud.bo_dieu_khien.xac_thuc.cho_phep_tu_dang_ky:
            ttk.Button(
                khung_phai, text="Đăng ký tài khoản", command=ud.bao_ve(self.mo_dang_ky)
            ).pack(fill="x", ipady=5, pady=(10, 0))
        else:
            tao_nhan(khung_phai, "Tài khoản do quản trị viên cấp.", 10, MAU_MO).pack(anchor="w", pady=(10, 0))
        o_tai_khoan.focus_set()
        o_mat_khau.bind("<Return>", ud.bao_ve(lambda _: thuc_hien_dang_nhap()))
        if "Demo" in ud.loai_csdl:
            tao_nhan(khung_phai, "Dữ liệu minh họa", 11, in_dam=True).pack(anchor="w", pady=(20, 7))
            tao_nhan(
                khung_phai,
                "sv01  ·  gv01  ·  daotao  ·  admin\nMật khẩu: Demo@123",
                11,
                MAU_MO,
                justify="left",
            ).pack(anchor="w")
        tao_nhan(khung_phai, ud.loai_csdl, 10, MAU_MO).pack(side="bottom", anchor="w")

    def mo_dang_ky(self):
        def dien_tai_khoan(ten_dn):
            self.o_tai_khoan.delete(0, tk.END)
            self.o_tai_khoan.insert(0, ten_dn)
            self.o_mat_khau.delete(0, tk.END)
            self.ung_dung.cua_so.after_idle(self.o_mat_khau.focus_set)

        RegisterDialog(self.ung_dung, dien_tai_khoan).hien_thi()

    def lay_thong_tin_dang_nhap(self):
        return self.o_tai_khoan.get(), self.o_mat_khau.get()
