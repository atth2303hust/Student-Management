"""Lớp trừu tượng Nguoi và ngoại lệ nghiệp vụ dùng chung."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


class LoiNghiepVu(ValueError):
    """Vi phạm hợp đồng dữ liệu hoặc quy tắc nghiệp vụ."""


def bat_buoc(gia_tri, nhan):
    chuoi = str(gia_tri or "").strip()
    if not chuoi:
        raise LoiNghiepVu(f"{nhan} không được để trống.")
    return chuoi


@dataclass(frozen=True, init=False)
class Nguoi(ABC):
    __ma: str
    _ho_ten: str

    def __init__(self, ma: str, ho_ten: str):
        object.__setattr__(self, "_Nguoi__ma", bat_buoc(ma, "Định danh"))
        object.__setattr__(self, "_ho_ten", bat_buoc(ho_ten, "Họ tên"))

    ma = property(lambda self: self.__ma)
    ho_ten = property(lambda self: self._ho_ten)

    @abstractmethod
    def ten_hien_thi(self) -> str:
        pass
