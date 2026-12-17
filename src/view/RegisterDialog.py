"""Hộp thoại đăng ký tài khoản sinh viên mới."""
import tkinter as tk
from tkinter import messagebox

from src.model import LoiNghiepVu
from .StyleUtil import FormModal


class RegisterDialog:
    def __init__(self, ung_dung, khi_thanh_cong):
        self.ung_dung = ung_dung
        self.khi_thanh_cong = khi_thanh_cong

    def hien_thi(self):
        ud = self.ung_dung
        tham_chieu = ud.bo_dieu_khien.xac_thuc.lua_chon_dang_ky()
        if not tham_chieu["program"] or not tham_chieu["cohort"]:
            raise LoiNghiepVu("Chưa có danh mục chương trình hoặc khóa. Vui lòng liên hệ cán bộ đào tạo.")

        ds_chuong_trinh = {f"{dong['id']} — {dong['name']}": dong["id"] for dong in tham_chieu["program"]}
        ds_khoa = {f"{dong['id']} — {dong['name']}": dong["id"] for dong in tham_chieu["cohort"]}
        chon_ct = "-- Chọn chương trình --"
        chon_khoa = "-- Chọn khóa --"
        cac_truong = [
            ("full_name", "Họ và tên"),
            ("student_code", "Mã sinh viên (MSSV)"),
            ("program_id", "Chương trình"),
            ("cohort_id", "Khóa"),
            ("username", "Tên đăng nhập"),
            ("password", "Mật khẩu (ít nhất 8 ký tự)"),
            ("confirm_password", "Nhập lại mật khẩu"),
        ]

        hop_thoai = None

        def xu_ly_dang_ky(du_lieu):
            if du_lieu["program_id"] not in ds_chuong_trinh or du_lieu["cohort_id"] not in ds_khoa:
                raise LoiNghiepVu("Vui lòng chọn chương trình và khóa.")
            ten_dn = ud.bo_dieu_khien.xac_thuc.dang_ky(
                du_lieu["full_name"],
                du_lieu["student_code"],
                ds_chuong_trinh[du_lieu["program_id"]],
                ds_khoa[du_lieu["cohort_id"]],
                du_lieu["username"],
                du_lieu["password"],
                du_lieu["confirm_password"],
            )
            messagebox.showinfo(
                "Đăng ký thành công",
                "Tài khoản sinh viên đã được tạo. Bạn có thể đăng nhập ngay.",
                parent=hop_thoai,
            )
            self.khi_thanh_cong(ten_dn)

        hop_thoai = FormModal(
            ud.cua_so,
            "Đăng ký tài khoản sinh viên",
            cac_truong,
            xu_ly_dang_ky,
            mac_dinh={"program_id": chon_ct, "cohort_id": chon_khoa},
            lua_chon={"program_id": [chon_ct, *ds_chuong_trinh], "cohort_id": [chon_khoa, *ds_khoa]},
            truong_mat=("password", "confirm_password"),
            nhan_nut="Đăng ký",
        )
        return hop_thoai
