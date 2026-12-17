"""Giao diện và lớp trừu tượng cho mẫu Factory Method xuất báo cáo."""
import os
from abc import ABC, abstractmethod
from pathlib import Path
from tempfile import NamedTemporaryFile


def xuat_nguyen_tu(duong_dan, ham_ghi):
    duong_dan = Path(duong_dan).expanduser()
    with NamedTemporaryFile(dir=duong_dan.parent, suffix=duong_dan.suffix, delete=False) as tep_tam:
        duong_dan_tam = Path(tep_tam.name)
    try:
        ham_ghi(duong_dan_tam)
        os.replace(duong_dan_tam, duong_dan)
    finally:
        duong_dan_tam.unlink(missing_ok=True)
    return duong_dan


class BoXuatFile(ABC):
    @abstractmethod
    def xuat(self, du_lieu, duong_dan):
        """Xuất dữ liệu báo cáo ra tệp."""


class NhaMayTaoBaoCao(ABC):
    @abstractmethod
    def tao_bo_xuat(self) -> BoXuatFile:
        """Tạo đối tượng xuất báo cáo cụ thể."""
