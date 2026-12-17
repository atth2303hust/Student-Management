"""Dịch vụ bảng điểm và tổng hợp GPA (UC05)."""
from src.services.DichVuCoBan import DichVuCoBan
from src.model import BangDiem, DongBangDiem
from src.services.BaoMat import khoa_cua_sinh_vien


def lay_bang_diem(giao_dich, ma_sinh_vien, ma_hoc_ky=None):
    cac_dong = []
    for dong in giao_dich.kho.tat_ca("enrollment", student_id=ma_sinh_vien, status="ACTIVE"):
        ho_so = giao_dich.diem.lay(dong["id"])
        if not ho_so.da_cong_bo:
            continue
        lop = giao_dich.kho.lop_hoc_phan(dong["section_id"])
        if ma_hoc_ky and lop.ma_hoc_ky != ma_hoc_ky:
            continue
        hp = giao_dich.kho.hoc_phan(lop.ma_hoc_phan)
        cac_dong.append(
            DongBangDiem(hp.ma, hp.ten, lop.ma_hoc_ky, lop.ma, hp.so_tin_chi, ho_so.ket_qua)
        )
    return BangDiem(ma_sinh_vien, tuple(cac_dong))


class DichVuBangDiem(DichVuCoBan):
    def xem_bang_diem(self, phien, ma_sinh_vien, bo_loc=None):
        with self.csdl.mo_giao_dich() as gd:
            self.kiem_tra_quyen(
                gd,
                phien,
                "transcript.read",
                ma_sinh_vien=ma_sinh_vien,
                ma_khoa=khoa_cua_sinh_vien(gd.kho, ma_sinh_vien),
            )
            return lay_bang_diem(gd, ma_sinh_vien, (bo_loc or {}).get("term_id"))
