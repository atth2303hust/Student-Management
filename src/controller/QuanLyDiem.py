"""Controller nhập và công bố điểm học phần (UC06, UC07)."""
from src.controller import DieuKhienCoBan


class QuanLyDiem(DieuKhienCoBan):
    def lay_so_diem(self, phien, ma_lop):
        return self.dich_vu.lay_so_diem(phien, ma_lop)

    def nhap_diem(self, phien, ma_dang_ky, ma_thanh_phan, diem):
        return self.dich_vu.nhap_diem(phien, ma_dang_ky, ma_thanh_phan, diem)

    def de_nghi_cong_bo(self, phien, ma_lop):
        return self.dich_vu.de_nghi_cong_bo(phien, ma_lop)

    def cong_bo_diem(self, phien, ma_lop):
        return self.dich_vu.cong_bo_diem(phien, ma_lop)
