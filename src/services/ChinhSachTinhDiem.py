"""Mẫu Strategy tính điểm học phần."""
from abc import ABC, abstractmethod
from math import isclose, isfinite
from src.model import LoiNghiepVu
from src.model import KetQuaDiem


class ChinhSachTinhDiem(ABC):
    @abstractmethod
    def tinh_diem(self, diem_thanh_phan, trong_so):
        """Tính tổng kết thang 10, điểm hệ 4 và kết quả đạt."""


class ChinhSachThuong(ChinhSachTinhDiem):
    def tinh_diem(self, diem_thanh_phan, trong_so):
        if not diem_thanh_phan or diem_thanh_phan.keys() != trong_so.keys():
            raise LoiNghiepVu("BR09: Thiếu điểm thành phần.")
        if any(not isfinite(v) or not 0 <= v <= 10 for v in diem_thanh_phan.values()):
            raise LoiNghiepVu("BR09: Điểm chuẩn hóa phải thuộc [0, 10].")
        if any(not isfinite(w) or w < 0 for w in trong_so.values()) or not isclose(sum(trong_so.values()), 1.0, abs_tol=1e-8):
            raise LoiNghiepVu("BR10: Tổng trọng số phải bằng 1.")
        tong = round(sum(diem_thanh_phan[k] * trong_so[k] for k in diem_thanh_phan), 2)
        for nguong, diem_4 in ((8.5, 4.0), (7, 3.0), (5.5, 2.0), (4, 1.0), (0, 0.0)):
            if tong >= nguong:
                return KetQuaDiem(tong >= 4, diem_4, tong)
        raise LoiNghiepVu("Điểm tổng kết không hợp lệ.")


class ChinhSachDatKhongDat(ChinhSachTinhDiem):
    def tinh_diem(self, diem_thanh_phan, trong_so):
        if not diem_thanh_phan or diem_thanh_phan.keys() != trong_so.keys():
            raise LoiNghiepVu("BR09: Thiếu điểm thành phần.")
        if any(not isfinite(v) or not 0 <= v <= 10 for v in diem_thanh_phan.values()):
            raise LoiNghiepVu("BR09: Điểm chuẩn hóa phải thuộc [0, 10].")
        tong = round(sum(diem_thanh_phan.values()) / len(diem_thanh_phan), 2)
        return KetQuaDiem(tong >= 5, None, tong)
