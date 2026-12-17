"""Màn hình lớp đã đăng ký và rút lớp (UC04a, UC04b)."""
from tkinter import messagebox

from src.view.StyleUtil import KhungCoBan, dong_dang_chon, tao_bang


class EnrollmentPanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        cac_dong = [
            dong
            for dong in ud.bo_dieu_khien.dang_ky.danh_sach_dang_ky(ud.phien)
            if dong["status"] == "ACTIVE"
        ]
        thanh_cong_cu = ud.thanh_cong_cu("Các lượt học đang hiệu lực")
        bang = tao_bang(
            ud.the_noi_dung,
            [
                ("section_id", "Mã lớp", 85),
                ("course", "Học phần", 230),
                ("term", "Học kỳ", 125),
                ("credits", "TC", 60),
                ("schedule", "Lịch", 190),
                ("status", "Trạng thái", 120),
            ],
            cac_dong,
        )

        def rut_lop():
            dong = self.chon_lop(bang)
            if messagebox.askyesno("Rút lớp", f"Xác nhận rút lớp {dong['section_id']}?", parent=ud.cua_so):
                ud.bo_dieu_khien.dang_ky.xu_ly_yeu_cau(ud.phien, "withdraw", dong["id"])
                messagebox.showinfo("Thành công", "Đã rút lớp học phần.", parent=ud.cua_so)
                ud.lam_moi()

        ud.nut(thanh_cong_cu, "Rút lớp đã chọn", rut_lop, True)

    def chon_lop(self, bang):
        return dong_dang_chon(bang)
