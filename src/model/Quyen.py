"""Thực thể Quyen."""
from dataclasses import dataclass


@dataclass(frozen=True, init=False)
class Quyen:
    __ma: str
    __ma_hanh_dong: str

    def __init__(self, ma: str, ma_hanh_dong: str):
        object.__setattr__(self, "_Quyen__ma", ma)
        object.__setattr__(self, "_Quyen__ma_hanh_dong", ma_hanh_dong)

    ma = property(lambda self: self.__ma)
    ma_hanh_dong = property(lambda self: self.__ma_hanh_dong)

    def khop_ma(self, ma_thao_tac):
        return self.ma_hanh_dong == ma_thao_tac
