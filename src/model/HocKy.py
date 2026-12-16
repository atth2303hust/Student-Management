"""Thực thể HocKy."""
from dataclasses import dataclass
from datetime import datetime
from .Nguoi import LoiNghiepVu


@dataclass(frozen=True, init=False)
class HocKy:
    __ma: str
    __ten: str
    __mo_dang_ky: datetime
    __dong_dang_ky: datetime
    __han_rut: datetime
    __tin_chi_toi_da: int

    def __init__(self, ma: str, ten: str, mo_dang_ky: datetime, dong_dang_ky: datetime,
                 han_rut: datetime, tin_chi_toi_da: int):
        object.__setattr__(self, "_HocKy__ma", ma)
        object.__setattr__(self, "_HocKy__ten", ten)
        object.__setattr__(self, "_HocKy__mo_dang_ky", mo_dang_ky)
        object.__setattr__(self, "_HocKy__dong_dang_ky", dong_dang_ky)
        object.__setattr__(self, "_HocKy__han_rut", han_rut)
        object.__setattr__(self, "_HocKy__tin_chi_toi_da", tin_chi_toi_da)
        self.__post_init__()

    ma = property(lambda self: self.__ma)
    ten = property(lambda self: self.__ten)
    mo_dang_ky = property(lambda self: self.__mo_dang_ky)
    dong_dang_ky = property(lambda self: self.__dong_dang_ky)
    han_rut = property(lambda self: self.__han_rut)
    tin_chi_toi_da = property(lambda self: self.__tin_chi_toi_da)

    def __post_init__(self):
        if not self.mo_dang_ky <= self.dong_dang_ky <= self.han_rut:
            raise LoiNghiepVu("Thứ tự thời hạn học kỳ không hợp lệ.")
        if type(self.tin_chi_toi_da) is not int or self.tin_chi_toi_da <= 0:
            raise LoiNghiepVu("Giới hạn tín chỉ phải dương.")

    def dang_mo_dang_ky(self, thoi_diem):
        return self.mo_dang_ky <= thoi_diem <= self.dong_dang_ky

    def co_the_rut(self, thoi_diem):
        return self.mo_dang_ky <= thoi_diem <= self.han_rut
