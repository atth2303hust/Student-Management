"""Đối tượng giá trị LichHoc (ca học phần)."""
from dataclasses import dataclass
from .Nguoi import LoiNghiepVu, bat_buoc


@dataclass(frozen=True)
class LichHoc:
    thu: int
    bat_dau: int
    ket_thuc: int
    phong: str

    def __post_init__(self):
        if not 2 <= self.thu <= 8 or not 0 <= self.bat_dau < self.ket_thuc <= 1440:
            raise LoiNghiepVu("Lịch học không hợp lệ (thứ 2-8, giờ bắt đầu < giờ kết thúc).")
        bat_buoc(self.phong, "Phòng học")

    def trung_lich(self, lich_khac):
        return self.thu == lich_khac.thu and self.bat_dau < lich_khac.ket_thuc and lich_khac.bat_dau < self.ket_thuc

    def mo_ta(self):
        def gio_phut(so_phut):
            return f"{so_phut // 60:02d}:{so_phut % 60:02d}"

        ngay = f"T{self.thu}" if self.thu < 8 else "CN"
        return f"{ngay} {gio_phut(self.bat_dau)}–{gio_phut(self.ket_thuc)} · {self.phong}"
