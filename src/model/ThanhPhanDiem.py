"""Thực thể ThanhPhanDiem."""
from dataclasses import dataclass
from math import isfinite
from .Nguoi import LoiNghiepVu, bat_buoc


@dataclass(frozen=True, init=False)
class ThanhPhanDiem:
    __ma: str
    __ma_lop: str
    __ten: str
    __trong_so: float
    __diem_toi_da: float

    def __init__(self, ma: str, ma_lop: str, ten: str, trong_so: float, diem_toi_da: float):
        object.__setattr__(self, "_ThanhPhanDiem__ma", ma)
        object.__setattr__(self, "_ThanhPhanDiem__ma_lop", ma_lop)
        object.__setattr__(self, "_ThanhPhanDiem__ten", ten)
        object.__setattr__(self, "_ThanhPhanDiem__trong_so", trong_so)
        object.__setattr__(self, "_ThanhPhanDiem__diem_toi_da", diem_toi_da)
        self.__post_init__()

    ma = property(lambda self: self.__ma)
    ma_lop = property(lambda self: self.__ma_lop)
    ten = property(lambda self: self.__ten)
    trong_so = property(lambda self: self.__trong_so)
    diem_toi_da = property(lambda self: self.__diem_toi_da)

    def __post_init__(self):
        bat_buoc(self.ten, "Tên thành phần")
        if not isfinite(self.trong_so) or self.trong_so < 0:
            raise LoiNghiepVu("BR10: Trọng số phải hữu hạn và không âm.")
        if not isfinite(self.diem_toi_da) or self.diem_toi_da <= 0:
            raise LoiNghiepVu("Thang điểm phải dương và hữu hạn.")

    def hop_le_diem(self, diem):
        return isfinite(diem) and 0 <= diem <= self.diem_toi_da
