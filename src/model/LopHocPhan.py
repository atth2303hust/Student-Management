"""Thực thể LopHocPhan."""
from dataclasses import dataclass
from .LichHoc import LichHoc
from .Nguoi import LoiNghiepVu, bat_buoc


@dataclass(frozen=True, init=False)
class LopHocPhan:
    __ma: str
    __ma_giang_vien: str
    __ma_hoc_phan: str
    __ma_hoc_ky: str
    __suc_chua: int
    __lich_hoc: tuple[LichHoc, ...]
    __da_cong_bo: bool
    __da_de_nghi_cong_bo: bool
    __ten_hoc_phan: str
    __so_tin_chi: int
    __ten_giang_vien: str
    __cho_con_lai: int | None
    __ma_khoa: str

    def __init__(
        self, ma: str, ma_giang_vien: str, ma_hoc_phan: str, ma_hoc_ky: str,
        suc_chua: int, lich_hoc: tuple[LichHoc, ...], da_cong_bo: bool = False,
        da_de_nghi_cong_bo: bool = False, *, ten_hoc_phan: str = "", so_tin_chi: int = 0,
        ten_giang_vien: str = "", cho_con_lai: int | None = None, ma_khoa: str = "",
    ):
        object.__setattr__(self, "_LopHocPhan__ma", ma)
        object.__setattr__(self, "_LopHocPhan__ma_giang_vien", ma_giang_vien)
        object.__setattr__(self, "_LopHocPhan__ma_hoc_phan", ma_hoc_phan)
        object.__setattr__(self, "_LopHocPhan__ma_hoc_ky", ma_hoc_ky)
        object.__setattr__(self, "_LopHocPhan__suc_chua", suc_chua)
        object.__setattr__(self, "_LopHocPhan__lich_hoc", tuple(lich_hoc))
        object.__setattr__(self, "_LopHocPhan__da_cong_bo", bool(da_cong_bo))
        object.__setattr__(self, "_LopHocPhan__da_de_nghi_cong_bo", bool(da_de_nghi_cong_bo))
        object.__setattr__(self, "_LopHocPhan__ten_hoc_phan", ten_hoc_phan)
        object.__setattr__(self, "_LopHocPhan__so_tin_chi", so_tin_chi)
        object.__setattr__(self, "_LopHocPhan__ten_giang_vien", ten_giang_vien)
        object.__setattr__(self, "_LopHocPhan__cho_con_lai", cho_con_lai)
        object.__setattr__(self, "_LopHocPhan__ma_khoa", ma_khoa)
        self.__post_init__()

    ma = property(lambda self: self.__ma)
    ma_giang_vien = property(lambda self: self.__ma_giang_vien)
    ma_hoc_phan = property(lambda self: self.__ma_hoc_phan)
    ma_hoc_ky = property(lambda self: self.__ma_hoc_ky)
    suc_chua = property(lambda self: self.__suc_chua)
    lich_hoc = property(lambda self: self.__lich_hoc)
    da_cong_bo = property(lambda self: self.__da_cong_bo)
    da_de_nghi_cong_bo = property(lambda self: self.__da_de_nghi_cong_bo)
    ten_hoc_phan = property(lambda self: self.__ten_hoc_phan)
    so_tin_chi = property(lambda self: self.__so_tin_chi)
    ten_giang_vien = property(lambda self: self.__ten_giang_vien)
    cho_con_lai = property(lambda self: self.__cho_con_lai)
    ma_khoa = property(lambda self: self.__ma_khoa)

    def __post_init__(self):
        bat_buoc(self.ma, "Mã lớp")
        if type(self.suc_chua) is not int or self.suc_chua <= 0 or not self.lich_hoc:
            raise LoiNghiepVu("Lớp phải có sức chứa dương và lịch học.")
        for i, ca in enumerate(self.lich_hoc):
            if any(ca.trung_lich(ca_khac) for ca_khac in self.lich_hoc[i + 1:]):
                raise LoiNghiepVu("Các buổi trong cùng lớp bị trùng lịch.")

    def con_cho(self, so_luong):
        return so_luong < self.suc_chua
