"""Controller đăng ký và rút lớp học phần (UC04a, UC04b)."""
from .DieuKhienCoBan import DieuKhienCoBan


class QuanLyDangKy(DieuKhienCoBan):
    def xu_ly_yeu_cau(self, phien, hanh_dong, ma):
        if hanh_dong == "enroll":
            return self.dich_vu.dang_ky_lop(phien, ma)
        if hanh_dong == "withdraw":
            return self.dich_vu.rut_lop(phien, ma)
        raise ValueError("Yêu cầu đăng ký không hợp lệ.")

    def danh_sach_dang_ky(self, phien):
        return self.dich_vu.danh_sach_dang_ky(phien)
