"""Controller danh mục đào tạo và mở lớp học phần (UC08)."""
from .DieuKhienCoBan import DieuKhienCoBan


class QuanLyDanhMuc(DieuKhienCoBan):
    def mo_lop_hoc_phan(self, phien, ma_hoc_phan, ma_hoc_ky, cau_hinh):
        return self.dich_vu.mo_lop_hoc_phan(phien, ma_hoc_phan, ma_hoc_ky, cau_hinh)

    def cap_nhat_danh_muc(self, phien, bang, thay_doi, *, tao_moi=None):
        return self.dich_vu.cap_nhat_danh_muc(phien, bang, thay_doi, tao_moi=tao_moi)

    def lay_tham_chieu(self, phien):
        return self.dich_vu.lay_du_lieu_tham_chieu(phien)

    def them_giang_vien(self, phien, ma_giang_vien, ho_ten, ma_bo_mon):
        return self.dich_vu.them_giang_vien(phien, ma_giang_vien, ho_ten, ma_bo_mon)

    def danh_sach_giang_vien(self, phien):
        return self.dich_vu.danh_sach_giang_vien(phien)

    def gan_mon_chuong_trinh(self, phien, ma_chuong_trinh, ma_hoc_phan, bat_buoc_hoc):
        return self.dich_vu.gan_mon_chuong_trinh(phien, ma_chuong_trinh, ma_hoc_phan, bat_buoc_hoc)
