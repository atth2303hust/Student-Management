"""Thực thể ThongBao."""
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, init=False)
class ThongBao:
    __ma: str
    __ma_sinh_vien: str
    __noi_dung: str
    __thoi_diem_tao: datetime

    def __init__(self, ma: str, ma_sinh_vien: str, noi_dung: str, thoi_diem_tao: datetime):
        object.__setattr__(self, "_ThongBao__ma", ma)
        object.__setattr__(self, "_ThongBao__ma_sinh_vien", ma_sinh_vien)
        object.__setattr__(self, "_ThongBao__noi_dung", noi_dung)
        object.__setattr__(self, "_ThongBao__thoi_diem_tao", thoi_diem_tao)

    ma = property(lambda self: self.__ma)
    ma_sinh_vien = property(lambda self: self.__ma_sinh_vien)
    noi_dung = property(lambda self: self.__noi_dung)
    thoi_diem_tao = property(lambda self: self.__thoi_diem_tao)

    def lay_noi_dung(self):
        return self.noi_dung
