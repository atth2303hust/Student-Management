"""Thực thể BoMon."""
from dataclasses import dataclass


@dataclass(frozen=True, init=False)
class BoMon:
    __ma: str
    __ten: str
    __ma_khoa: str

    def __init__(self, ma: str, ten: str, ma_khoa: str):
        object.__setattr__(self, "_BoMon__ma", ma)
        object.__setattr__(self, "_BoMon__ten", ten)
        object.__setattr__(self, "_BoMon__ma_khoa", ma_khoa)

    ma = property(lambda self: self.__ma)
    ten = property(lambda self: self.__ten)
    ma_khoa = property(lambda self: self.__ma_khoa)

    def lay_ten(self):
        return self.ten
