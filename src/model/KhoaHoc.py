"""Thực thể KhoaHoc."""
from dataclasses import dataclass


@dataclass(frozen=True, init=False)
class KhoaHoc:
    __ma: str
    __nam_nhap_hoc: int
    __ten: str

    def __init__(self, ma: str, nam_nhap_hoc: int, ten: str):
        object.__setattr__(self, "_KhoaHoc__ma", ma)
        object.__setattr__(self, "_KhoaHoc__nam_nhap_hoc", nam_nhap_hoc)
        object.__setattr__(self, "_KhoaHoc__ten", ten)

    ma = property(lambda self: self.__ma)
    nam_nhap_hoc = property(lambda self: self.__nam_nhap_hoc)
    ten = property(lambda self: self.__ten)

    def lay_ten(self):
        return self.ten
