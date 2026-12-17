"""Màn hình tra cứu lớp học phần (UC03)."""
import tkinter as tk
from tkinter import messagebox

from src.view.StyleUtil import KhungCoBan, MAU_TRANG, dong_dang_chon, tao_bang


class SectionPanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        tham_chieu = ud.bo_dieu_khien.danh_muc.lay_tham_chieu(ud.phien)
        thanh_loc = ud.thanh_cong_cu()
        hoc_ky = ud.bo_loc(thanh_loc, "Học kỳ", "", [""] + [r["id"] for r in tham_chieu["term"]])
        tu_khoa = ud.bo_loc(thanh_loc, "Tìm kiếm")
        khung_bang = tk.Frame(ud.the_noi_dung, bg=MAU_TRANG)
        cot = [
            ("id", "Mã lớp", 85),
            ("course", "Học phần", 220),
            ("term_id", "Học kỳ", 110),
            ("credits", "TC", 60),
            ("lecturer", "Giảng viên", 180),
            ("schedule", "Lịch học", 200),
            ("seats", "Còn chỗ", 75),
            ("published", "Trạng thái", 125),
        ]

        def tai_du_lieu():
            for con in khung_bang.winfo_children():
                con.destroy()
            cac_dong = ud.bo_dieu_khien.lop_hoc_phan.tim_lop_hoc_phan(ud.phien, hoc_ky.get(), {"search": tu_khoa.get()})
            ud.bang_lop = tao_bang(khung_bang, cot, cac_dong)

        thanh_tac_vu = ud.thanh_cong_cu()
        thanh_tac_vu.pack_configure(pady=(8, 0))
        ud.nut(thanh_tac_vu, "Tìm / Làm mới", tai_du_lieu)

        def xem_chi_tiet():
            dong = dong_dang_chon(ud.bang_lop)
            noi_dung = "\n".join(f"{tieu_de}: {dong[ma]}" for ma, tieu_de, _ in cot)
            messagebox.showinfo("Chi tiết lớp học phần", noi_dung, parent=ud.cua_so)

        ud.nut(thanh_tac_vu, "Xem chi tiết", xem_chi_tiet)
        if "enrollment.write" in ud.tap_quyen:
            def dang_ky():
                dong = ud.man_hinh_dang_ky.chon_lop(ud.bang_lop)
                mo_ta = f"{dong['id']} - {dong['course']}\n{dong['lecturer']}\n{dong['schedule']}\nCòn {dong['seats']} chỗ."
                if messagebox.askyesno("Đăng ký", f"{mo_ta}\n\nXác nhận đăng ký?", parent=ud.cua_so):
                    ud.bo_dieu_khien.dang_ky.xu_ly_yeu_cau(ud.phien, "enroll", dong["id"])
                    messagebox.showinfo("Thành công", "Đăng ký lớp thành công.", parent=ud.cua_so)
                    tai_du_lieu()

            ud.nut(thanh_tac_vu, "Đăng ký lớp", dang_ky, True)
        khung_bang.pack(fill="both", expand=True)
        tai_du_lieu()
