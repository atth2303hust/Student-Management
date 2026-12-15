"""Controller tra cứu lớp học phần (UC03)."""
from .DieuKhienCoBan import DieuKhienCoBan


class QuanLyLopHocPhan(DieuKhienCoBan):
    def tim_lop_hoc_phan(self, phien, ma_hoc_ky="", bo_loc=None):
        return [
            dict(
                id=lop.ma,
                course_id=lop.ma_hoc_phan,
                course=lop.ten_hoc_phan,
                credits=lop.so_tin_chi,
                term_id=lop.ma_hoc_ky,
                lecturer=lop.ten_giang_vien,
                schedule="; ".join(ca.mo_ta() for ca in lop.lich_hoc),
                seats=lop.cho_con_lai,
                capacity=lop.suc_chua,
                published="Đã công bố" if lop.da_cong_bo else "Đề nghị công bố" if lop.da_de_nghi_cong_bo else "Đang mở",
                faculty_id=lop.ma_khoa,
            )
            for lop in self.dich_vu.tim_lop_hoc_phan(phien, ma_hoc_ky, bo_loc)
        ]
