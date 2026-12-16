"""Thực thể SinhVien và trạng thái học vụ."""
from enum import Enum
from .Nguoi import Nguoi, LoiNghiepVu, bat_buoc


class TrangThaiSinhVien(str, Enum):
    DANG_HOC = "ACTIVE"
    DINH_CHI = "SUSPENDED"
    DA_KHOA = "LOCKED"


class SinhVien(Nguoi):
    def __init__(self, ma, ho_ten, ma_sinh_vien, ma_chuong_trinh, ma_khoa_hoc, trang_thai,
                 ten_chuong_trinh="", ten_khoa_hoc=""):
        super().__init__(ma, ho_ten)
        self.__ma_sinh_vien = bat_buoc(ma_sinh_vien, "BR01: Mã sinh viên")
        self.__ma_chuong_trinh = bat_buoc(ma_chuong_trinh, "Chương trình")
        self.__ma_khoa_hoc = bat_buoc(ma_khoa_hoc, "Khóa")
        self.doi_trang_thai(trang_thai)
        self.__ten_chuong_trinh = ten_chuong_trinh
        self.__ten_khoa_hoc = ten_khoa_hoc

    ma_sinh_vien = property(lambda self: self.__ma_sinh_vien)
    ma_chuong_trinh = property(lambda self: self.__ma_chuong_trinh)
    ma_khoa_hoc = property(lambda self: self.__ma_khoa_hoc)
    trang_thai = property(lambda self: self.__trang_thai)
    ten_chuong_trinh = property(lambda self: self.__ten_chuong_trinh)
    ten_khoa_hoc = property(lambda self: self.__ten_khoa_hoc)

    def ten_hien_thi(self):
        return f"{self.ma_sinh_vien} - {self.ho_ten}"

    def doi_trang_thai(self, trang_thai_moi):
        try:
            self.__trang_thai = TrangThaiSinhVien(trang_thai_moi)
        except (TypeError, ValueError) as exc:
            raise LoiNghiepVu("Trạng thái sinh viên không hợp lệ.") from exc
