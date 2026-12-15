"""Controller xem bảng điểm sinh viên (UC05)."""
from src.controller import DieuKhienCoBan


class QuanLyBangDiem(DieuKhienCoBan):
    def xem_bang_diem(self, phien, ma_sinh_vien, ma_hoc_ky=""):
        return self.dich_vu.xem_bang_diem(phien, ma_sinh_vien, {"term_id": ma_hoc_ky})
