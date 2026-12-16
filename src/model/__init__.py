"""Các lớp đại diện cho các thực thể trong hệ thống."""
from .BangDiem import BangDiem, DongBangDiem
from .BoMon import BoMon
from .ChuongTrinh import ChuongTrinh, MonChuongTrinh
from .DangKyHocPhan import DangKyHocPhan, TrangThaiDangKy
from .GiangVien import GiangVien
from .HocKy import HocKy
from .HocPhan import HocPhan
from .KetQuaDiem import HoSoDiem, KetQuaDiem
from .Khoa import Khoa
from .KhoaHoc import KhoaHoc
from .LichHoc import LichHoc
from .LopHocPhan import LopHocPhan
from .Nguoi import LoiNghiepVu, Nguoi, bat_buoc
from .NhatKyHeThong import NhatKyHeThong
from .Quyen import Quyen
from .SinhVien import SinhVien, TrangThaiSinhVien
from .TaiKhoan import TaiKhoan
from .ThanhPhanDiem import ThanhPhanDiem
from .ThongBao import ThongBao
from .VaiTro import VaiTro

__all__ = [
    "Nguoi", "LoiNghiepVu", "bat_buoc",
    "SinhVien", "TrangThaiSinhVien", "GiangVien",
    "Khoa", "BoMon", "ChuongTrinh", "MonChuongTrinh", "KhoaHoc",
    "HocPhan", "HocKy", "LichHoc", "LopHocPhan",
    "DangKyHocPhan", "TrangThaiDangKy",
    "ThanhPhanDiem", "KetQuaDiem", "HoSoDiem", "DongBangDiem", "BangDiem",
    "ThongBao", "TaiKhoan", "VaiTro", "Quyen", "NhatKyHeThong",
]
