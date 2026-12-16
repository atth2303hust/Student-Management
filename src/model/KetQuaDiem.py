"""Thực thể HoSoDiem và đối tượng giá trị KetQuaDiem."""
from dataclasses import dataclass
from types import MappingProxyType
from .Nguoi import LoiNghiepVu


@dataclass(frozen=True)
class KetQuaDiem:
    dat: bool
    diem_he_4: float | None
    tong_diem: float


class HoSoDiem:
    def __init__(self, ma_dang_ky, diem_thanh_phan=None, ket_qua=None, da_cong_bo=False):
        self.__ma_dang_ky = ma_dang_ky
        self.__diem_thanh_phan = dict(diem_thanh_phan or {})
        self.__ket_qua = ket_qua
        self.__da_cong_bo = bool(da_cong_bo)

    ma_dang_ky = property(lambda self: self.__ma_dang_ky)
    diem_thanh_phan = property(lambda self: MappingProxyType(self.__diem_thanh_phan))
    ket_qua = property(lambda self: self.__ket_qua)
    da_cong_bo = property(lambda self: self.__da_cong_bo)

    def dat_diem(self, thanh_phan, diem):
        if self.da_cong_bo:
            raise LoiNghiepVu("Bảng điểm đã công bố và khóa.")
        if not thanh_phan.hop_le_diem(diem):
            raise LoiNghiepVu(f"BR09: Điểm {thanh_phan.ten} phải nằm trong [0, {thanh_phan.diem_toi_da:g}].")
        self.__diem_thanh_phan[thanh_phan.ma] = diem

    def cong_bo(self, ket_qua):
        if self.da_cong_bo:
            raise LoiNghiepVu("Bảng điểm đã công bố.")
        self.__ket_qua = ket_qua
        self.__da_cong_bo = True
