"""Lớp dịch vụ cơ sở và các hàm tiện ích dùng chung."""
from datetime import datetime
from uuid import uuid4

from src.model import LoiNghiepVu
from src.services.CongKetNoi import NhaMayGiaoDich
from src.model import NhatKyHeThong
from src.services.BaoMat import LoiHetPhien


def tao_ma():
    return uuid4().hex


def hien_tai():
    return datetime.now()


def ghi_nhat_ky(kho, phien, hanh_dong, loai_doi_tuong, ma_doi_tuong, chi_tiet=""):
    nhat_ky = NhatKyHeThong(tao_ma(), phien.ma_tai_khoan, hanh_dong, loai_doi_tuong, ma_doi_tuong, hien_tai(), chi_tiet)
    kho.them(
        "audit_log",
        dict(
            id=nhat_ky.ma,
            actor_id=nhat_ky.ma_tac_nhan,
            action=nhat_ky.hanh_dong,
            target_type=nhat_ky.loai_doi_tuong,
            target_id=nhat_ky.ma_doi_tuong,
            occurred_at=nhat_ky.thoi_diem.isoformat(),
            detail=nhat_ky.chi_tiet,
        ),
    )


class DichVuCoBan:
    def __init__(self, csdl: NhaMayGiaoDich, quan_ly_phien, dich_vu_phan_quyen=None):
        self.csdl = csdl
        self.quan_ly_phien = quan_ly_phien
        self.dich_vu_phan_quyen = dich_vu_phan_quyen

    def kiem_tra_quyen(self, giao_dich, phien, hanh_dong, **doi_tuong):
        if self.dich_vu_phan_quyen is not None:
            self.dich_vu_phan_quyen.kiem_tra_quyen(giao_dich, phien, hanh_dong, **doi_tuong)
        else:
            self.quan_ly_phien.kiem_tra_quyen(giao_dich.kho, phien, hanh_dong, **doi_tuong)

    def co_quyen(self, giao_dich, phien, hanh_dong, **doi_tuong):
        try:
            self.kiem_tra_quyen(giao_dich, phien, hanh_dong, **doi_tuong)
            return True
        except LoiHetPhien:
            raise
        except LoiNghiepVu:
            return False
