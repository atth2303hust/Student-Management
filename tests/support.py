"""Fixture kiểm thử tích hợp trên CSDL SQLite tạm."""
import tempfile
from pathlib import Path

from src.database import KetNoiCSDL
from src.model import LoiNghiepVu
from src.main import khoi_tao_ung_dung
from src.services.KhoiTaoDuLieu import khoi_tao_du_lieu_mau


class SystemFixture:
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.csdl = KetNoiCSDL(duong_dan=Path(self.temp.name) / "db.sqlite")
        self.csdl.khoi_tao()
        khoi_tao_du_lieu_mau(self.csdl)
        self.ung_dung = khoi_tao_ung_dung(self.csdl)
        self.sv = self.dang_nhap("sv01")
        self.sv2 = self.dang_nhap("sv02")
        self.gv = self.dang_nhap("gv01")
        self.dt = self.dang_nhap("daotao")
        self.admin = self.dang_nhap("admin")

    def dang_nhap(self, ten_dang_nhap):
        return self.ung_dung.xac_thuc.dang_nhap(ten_dang_nhap, "Demo@123")

    def dang_ky_lop(self, phien, ma_lop):
        return self.ung_dung.dang_ky.xu_ly_yeu_cau(phien, "enroll", ma_lop)

    def kiem_tra_loi(self, quy_tac, ham, *tham_so):
        with self.assertRaisesRegex(LoiNghiepVu, quy_tac):
            ham(*tham_so)

    def luu_diem_mau(self):
        for ma_dk in ("E002", "E003"):
            for ma_tp, diem in (("20201-GK", 8), ("20201-CK", 9)):
                self.ung_dung.diem.nhap_diem(self.gv, ma_dk, ma_tp, diem)
