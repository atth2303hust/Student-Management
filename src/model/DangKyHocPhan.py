"""Thực thể DangKyHocPhan và trạng thái đăng ký."""
from enum import Enum
from .Nguoi import LoiNghiepVu, bat_buoc


class TrangThaiDangKy(str, Enum):
    DANG_HOC = "ACTIVE"
    DA_RUT = "WITHDRAWN"


class DangKyHocPhan:
    def __init__(self, ma, ma_sinh_vien, ma_lop, trang_thai, thoi_diem_dang_ky):
        self.__ma = bat_buoc(ma, "Mã lượt học")
        self.__ma_sinh_vien = bat_buoc(ma_sinh_vien, "Sinh viên")
        self.__ma_lop = bat_buoc(ma_lop, "Lớp")
        self.__trang_thai = TrangThaiDangKy(trang_thai)
        self.__thoi_diem_dang_ky = thoi_diem_dang_ky

    ma = property(lambda self: self.__ma)
    ma_sinh_vien = property(lambda self: self.__ma_sinh_vien)
    ma_lop = property(lambda self: self.__ma_lop)
    trang_thai = property(lambda self: self.__trang_thai)
    thoi_diem_dang_ky = property(lambda self: self.__thoi_diem_dang_ky)

    def rut_lop(self):
        if self.trang_thai != TrangThaiDangKy.DANG_HOC:
            raise LoiNghiepVu("Lượt học đã được rút.")
        self.__trang_thai = TrangThaiDangKy.DA_RUT
