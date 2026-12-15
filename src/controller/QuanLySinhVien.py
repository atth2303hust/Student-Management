"""Controller hồ sơ sinh viên và thông báo (UC02)."""
from .DieuKhienCoBan import DieuKhienCoBan


class QuanLySinhVien(DieuKhienCoBan):
    @staticmethod
    def _dong_ho_so(sv):
        return dict(
            id=sv.ma,
            student_code=sv.ma_sinh_vien,
            full_name=sv.ho_ten,
            status=sv.trang_thai.value,
            program_id=sv.ma_chuong_trinh,
            cohort_id=sv.ma_khoa_hoc,
            program=sv.ten_chuong_trinh,
            cohort=sv.ten_khoa_hoc,
        )

    def xem_ho_so(self, phien, ma_sinh_vien):
        return self._dong_ho_so(self.dich_vu.xem_ho_so(phien, ma_sinh_vien))

    def cap_nhat_ho_so(self, phien, ma_sinh_vien, thay_doi):
        return self.dich_vu.cap_nhat_ho_so(phien, ma_sinh_vien, thay_doi)

    def danh_sach_sinh_vien(self, phien):
        return [self._dong_ho_so(sv) for sv in self.dich_vu.danh_sach_sinh_vien(phien)]

    def them_sinh_vien(self, phien, du_lieu):
        return self.dich_vu.them_sinh_vien(phien, du_lieu)

    def danh_sach_thong_bao(self, phien):
        return self.dich_vu.danh_sach_thong_bao(phien)
