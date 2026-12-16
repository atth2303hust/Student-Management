"""Thực thể ChuongTrinh và MonChuongTrinh."""
from dataclasses import dataclass


@dataclass(frozen=True, init=False)
class ChuongTrinh:
    __ma: str
    __ten: str
    __ma_bo_mon: str

    def __init__(self, ma: str, ten: str, ma_bo_mon: str):
        object.__setattr__(self, "_ChuongTrinh__ma", ma)
        object.__setattr__(self, "_ChuongTrinh__ten", ten)
        object.__setattr__(self, "_ChuongTrinh__ma_bo_mon", ma_bo_mon)

    ma = property(lambda self: self.__ma)
    ten = property(lambda self: self.__ten)
    ma_bo_mon = property(lambda self: self.__ma_bo_mon)

    def lay_ten(self):
        return self.ten


@dataclass(frozen=True, init=False)
class MonChuongTrinh:
    __ma_chuong_trinh: str
    __ma_hoc_phan: str
    __bat_buoc_hoc: bool

    def __init__(self, ma_chuong_trinh: str, ma_hoc_phan: str, bat_buoc_hoc: bool):
        object.__setattr__(self, "_MonChuongTrinh__ma_chuong_trinh", ma_chuong_trinh)
        object.__setattr__(self, "_MonChuongTrinh__ma_hoc_phan", ma_hoc_phan)
        object.__setattr__(self, "_MonChuongTrinh__bat_buoc_hoc", bool(bat_buoc_hoc))

    ma_chuong_trinh = property(lambda self: self.__ma_chuong_trinh)
    ma_hoc_phan = property(lambda self: self.__ma_hoc_phan)
    bat_buoc_hoc = property(lambda self: self.__bat_buoc_hoc)

    def la_bat_buoc(self):
        return self.bat_buoc_hoc
