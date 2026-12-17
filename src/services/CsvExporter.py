"""Xuất báo cáo định dạng CSV."""
import csv
from .BoXuatFile import BoXuatFile, NhaMayTaoBaoCao, xuat_nguyen_tu


class CsvExporter(BoXuatFile):
    def xuat(self, du_lieu, duong_dan):
        def ghi(tep):
            with tep.open("w", newline="", encoding="utf-8-sig") as luong:
                bo_ghi = csv.writer(luong)
                bo_ghi.writerow(du_lieu[0])
                for dong in du_lieu[1]:
                    bo_ghi.writerow(
                        ["'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v for v in dong]
                    )

        return xuat_nguyen_tu(duong_dan, ghi)


class NhaMayCsv(NhaMayTaoBaoCao):
    def tao_bo_xuat(self) -> BoXuatFile:
        return CsvExporter()
