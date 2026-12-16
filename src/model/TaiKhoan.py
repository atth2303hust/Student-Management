"""Thực thể TaiKhoan."""


class TaiKhoan:
    def __init__(self, ma, ma_nguoi, ten_dang_nhap, mat_khau_bam, da_khoa):
        self.__ma = ma
        self.__ma_nguoi = ma_nguoi
        self.__ten_dang_nhap = ten_dang_nhap
        self.__mat_khau_bam = mat_khau_bam
        self.__da_khoa = bool(da_khoa)

    ma = property(lambda self: self.__ma)
    ma_nguoi = property(lambda self: self.__ma_nguoi)
    ten_dang_nhap = property(lambda self: self.__ten_dang_nhap)
    mat_khau_bam = property(lambda self: self.__mat_khau_bam)
    da_khoa = property(lambda self: self.__da_khoa)

    def duoc_dang_nhap(self):
        return not self.da_khoa
