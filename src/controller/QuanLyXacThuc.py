"""Controller xác thực và tự đăng ký tài khoản (UC01)."""
from src.controller import DieuKhienCoBan


class QuanLyXacThuc(DieuKhienCoBan):
    def dang_nhap(self, ten_dang_nhap, mat_khau):
        return self.dich_vu.dang_nhap(ten_dang_nhap, mat_khau)

    @property
    def cho_phep_tu_dang_ky(self):
        return self.dich_vu.cho_phep_tu_dang_ky

    def lua_chon_dang_ky(self):
        return self.dich_vu.lua_chon_dang_ky()

    def dang_ky(self, ho_ten, ma_sinh_vien, ma_chuong_trinh, ma_khoa_hoc,
                ten_dang_nhap, mat_khau, xac_nhan_mat_khau):
        return self.dich_vu.dang_ky_tai_khoan(
            ho_ten, ma_sinh_vien, ma_chuong_trinh, ma_khoa_hoc,
            ten_dang_nhap, mat_khau, xac_nhan_mat_khau,
        )

    def dang_xuat(self, phien):
        self.dich_vu.dang_xuat(phien)

    def doi_mat_khau(self, phien, mat_khau_cu, mat_khau_moi, xac_nhan_moi):
        self.dich_vu.doi_mat_khau(phien, mat_khau_cu, mat_khau_moi, xac_nhan_moi)

    def lay_quyen(self, phien):
        return self.dich_vu.lay_quyen(phien)
