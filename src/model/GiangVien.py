"""Thực thể GiangVien."""
from dataclasses import dataclass
from .Nguoi import Nguoi, bat_buoc


@dataclass(frozen=True, init=False)
class GiangVien(Nguoi):
    __ma_giang_vien: str
    __ma_bo_mon: str

    def __init__(self, ma: str, ho_ten: str, ma_giang_vien: str, ma_bo_mon: str):
        super().__init__(ma, ho_ten)
        object.__setattr__(self, "_GiangVien__ma_giang_vien", bat_buoc(ma_giang_vien, "Mã giảng viên"))
        object.__setattr__(self, "_GiangVien__ma_bo_mon", bat_buoc(ma_bo_mon, "Bộ môn"))

    ma_giang_vien = property(lambda self: self.__ma_giang_vien)
    ma_bo_mon = property(lambda self: self.__ma_bo_mon)

    def ten_hien_thi(self) -> str:
        return f"{self.ma_giang_vien} - {self.ho_ten}"
