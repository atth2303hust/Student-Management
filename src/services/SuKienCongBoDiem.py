"""Mẫu Observer - phát sự kiện sau khi giao dịch công bố điểm hoàn tất."""
from dataclasses import dataclass
from datetime import datetime
import logging


@dataclass(frozen=True)
class SuKienCongBoDiem:
    ma_lop: str
    thoi_diem_cong_bo: datetime


class KenhSuKien:
    def __init__(self):
        self.__bo_lang_nghe = {}

    def dang_ky(self, loai_su_kien, bo_xu_ly):
        self.__bo_lang_nghe.setdefault(loai_su_kien, []).append(bo_xu_ly)

    def phat_su_kien(self, su_kien):
        canh_bao = []
        for bo_xu_ly in self.__bo_lang_nghe.get(type(su_kien), ()):
            try:
                bo_xu_ly.xu_ly(su_kien)
            except Exception:
                logging.exception("Lỗi Observer: %s", type(bo_xu_ly).__name__)
                canh_bao.append(type(bo_xu_ly).__name__)
        return canh_bao
