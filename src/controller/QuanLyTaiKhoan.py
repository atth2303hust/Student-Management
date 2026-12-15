"""Controller quản trị tài khoản, phân quyền và nhật ký (UC10)."""
from src.controller import DieuKhienCoBan


class QuanLyTaiKhoan(DieuKhienCoBan):
    def cap_nhat_vai_tro(self, phien, ma_tai_khoan, ma_vai_tro, pham_vi, gan_moi):
        phuong_thuc = self.dich_vu.gan_vai_tro if gan_moi else self.dich_vu.thu_hoi_vai_tro
        return phuong_thuc(phien, ma_tai_khoan, ma_vai_tro, pham_vi)

    def pham_vi_vai_tro(self, phien):
        return self.dich_vu.pham_vi_vai_tro(phien)

    def danh_sach_tai_khoan(self, phien):
        return self.dich_vu.danh_sach_tai_khoan(phien)

    def danh_sach_nhat_ky(self, phien):
        return self.dich_vu.danh_sach_nhat_ky(phien)

    def khoa_mo_tai_khoan(self, phien, ma_tai_khoan, khoa_lai):
        return self.dich_vu.khoa_mo_tai_khoan(phien, ma_tai_khoan, khoa_lai)

    def tao_tai_khoan(self, phien, ma_nguoi, ten_dang_nhap, mat_khau):
        return self.dich_vu.tao_tai_khoan(phien, ma_nguoi, ten_dang_nhap, mat_khau)

    def danh_sach_nhan_su(self, phien):
        return self.dich_vu.danh_sach_nhan_su(phien)
