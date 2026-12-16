"""Thực thể NhatKyHeThong."""
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, init=False)
class NhatKyHeThong:
    __ma: str
    __ma_tac_nhan: str
    __hanh_dong: str
    __loai_doi_tuong: str
    __ma_doi_tuong: str
    __thoi_diem: datetime
    __chi_tiet: str

    def __init__(self, ma: str, ma_tac_nhan: str, hanh_dong: str, loai_doi_tuong: str,
                 ma_doi_tuong: str, thoi_diem: datetime, chi_tiet: str = ""):
        object.__setattr__(self, "_NhatKyHeThong__ma", ma)
        object.__setattr__(self, "_NhatKyHeThong__ma_tac_nhan", ma_tac_nhan)
        object.__setattr__(self, "_NhatKyHeThong__hanh_dong", hanh_dong)
        object.__setattr__(self, "_NhatKyHeThong__loai_doi_tuong", loai_doi_tuong)
        object.__setattr__(self, "_NhatKyHeThong__ma_doi_tuong", ma_doi_tuong)
        object.__setattr__(self, "_NhatKyHeThong__thoi_diem", thoi_diem)
        object.__setattr__(self, "_NhatKyHeThong__chi_tiet", chi_tiet)

    ma = property(lambda self: self.__ma)
    ma_tac_nhan = property(lambda self: self.__ma_tac_nhan)
    hanh_dong = property(lambda self: self.__hanh_dong)
    loai_doi_tuong = property(lambda self: self.__loai_doi_tuong)
    ma_doi_tuong = property(lambda self: self.__ma_doi_tuong)
    thoi_diem = property(lambda self: self.__thoi_diem)
    chi_tiet = property(lambda self: self.__chi_tiet)

    def mo_ta(self):
        return f"{self.thoi_diem}: {self.ma_tac_nhan} {self.hanh_dong} {self.loai_doi_tuong}/{self.ma_doi_tuong}"
