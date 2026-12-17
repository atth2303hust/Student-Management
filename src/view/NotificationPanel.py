"""Màn hình thông báo học vụ."""
from .StyleUtil import KhungCoBan, tao_bang, tao_nhan


class NotificationPanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        cac_dong = ud.bo_dieu_khien.sinh_vien.danh_sach_thong_bao(ud.phien)
        tao_nhan(ud.the_noi_dung, f"{len(cac_dong)} thông báo học vụ", 14, in_dam=True).pack(anchor="w")
        tao_bang(ud.the_noi_dung, [("created_at", "Thời điểm", 210), ("message", "Nội dung", 650)], cac_dong)
