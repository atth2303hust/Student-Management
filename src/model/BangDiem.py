"""Thực thể BangDiem và DongBangDiem."""
from dataclasses import dataclass
from .KetQuaDiem import KetQuaDiem


@dataclass(frozen=True)
class DongBangDiem:
    ma_hoc_phan: str
    ten_hoc_phan: str
    ma_hoc_ky: str
    ma_lop: str
    so_tin_chi: int
    ket_qua: KetQuaDiem


@dataclass(frozen=True, init=False)
class BangDiem:
    __ma_sinh_vien: str
    __cac_dong: tuple[DongBangDiem, ...]

    def __init__(self, ma_sinh_vien: str, cac_dong: tuple[DongBangDiem, ...]):
        object.__setattr__(self, "_BangDiem__ma_sinh_vien", ma_sinh_vien)
        object.__setattr__(self, "_BangDiem__cac_dong", tuple(cac_dong))

    ma_sinh_vien = property(lambda self: self.__ma_sinh_vien)
    cac_dong = property(lambda self: self.__cac_dong)

    def tinh_gpa(self):
        hop_le = [d for d in self.cac_dong if d.ket_qua.diem_he_4 is not None]
        tong_tin_chi = sum(d.so_tin_chi for d in hop_le)
        return sum(d.so_tin_chi * d.ket_qua.diem_he_4 for d in hop_le) / tong_tin_chi if tong_tin_chi else None

    def lay_ket_qua(self):
        return self.cac_dong

    def tin_chi_tich_luy(self):
        da_dat = {d.ma_hoc_phan: d.so_tin_chi for d in self.cac_dong if d.ket_qua.dat}
        return sum(da_dat.values())
