"""Thực thể HocPhan."""
from dataclasses import dataclass
from .Nguoi import LoiNghiepVu, bat_buoc


@dataclass(frozen=True, init=False)
class HocPhan:
    __ma: str
    __ten: str
    __so_tin_chi: int
    __ma_bo_mon: str
    __chinh_sach: str
    __ds_tien_quyet: tuple[str, ...]

    def __init__(self, ma: str, ten: str, so_tin_chi: int, ma_bo_mon: str,
                 chinh_sach: str = "REGULAR", ds_tien_quyet: tuple[str, ...] = ()):
        object.__setattr__(self, "_HocPhan__ma", ma)
        object.__setattr__(self, "_HocPhan__ten", ten)
        object.__setattr__(self, "_HocPhan__so_tin_chi", so_tin_chi)
        object.__setattr__(self, "_HocPhan__ma_bo_mon", ma_bo_mon)
        object.__setattr__(self, "_HocPhan__chinh_sach", chinh_sach)
        object.__setattr__(self, "_HocPhan__ds_tien_quyet", tuple(ds_tien_quyet))
        self.__post_init__()

    ma = property(lambda self: self.__ma)
    ten = property(lambda self: self.__ten)
    so_tin_chi = property(lambda self: self.__so_tin_chi)
    ma_bo_mon = property(lambda self: self.__ma_bo_mon)
    chinh_sach = property(lambda self: self.__chinh_sach)
    ds_tien_quyet = property(lambda self: self.__ds_tien_quyet)

    def __post_init__(self):
        bat_buoc(self.ma, "Mã học phần")
        bat_buoc(self.ten, "Tên học phần")
        if type(self.so_tin_chi) is not int or self.so_tin_chi <= 0:
            raise LoiNghiepVu("Số tín chỉ phải dương.")
        if self.chinh_sach not in ("REGULAR", "PASS_FAIL"):
            raise LoiNghiepVu("Chính sách điểm không hợp lệ.")

    def lay_ds_tien_quyet(self):
        return self.ds_tien_quyet
