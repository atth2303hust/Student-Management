"""Controller thống kê và xuất báo cáo học vụ (UC09)."""
from .DieuKhienCoBan import DieuKhienCoBan


class QuanLyBaoCao(DieuKhienCoBan):
    def lay_du_lieu(self, phien, bo_loc):
        return self.dich_vu.lay_du_lieu(phien, bo_loc)

    def yeu_cau_xuat(self, phien, bo_loc, dinh_dang, duong_dan):
        return self.dich_vu.xuat_bao_cao(phien, bo_loc, dinh_dang, duong_dan)
