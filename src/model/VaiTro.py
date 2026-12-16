"""Thực thể VaiTro."""
from dataclasses import dataclass


@dataclass(frozen=True, init=False)
class VaiTro:
    __ma: str
    __ten: str
    __tap_quyen: frozenset[str]

    def __init__(self, ma: str, ten: str, tap_quyen: frozenset[str] = frozenset()):
        object.__setattr__(self, "_VaiTro__ma", ma)
        object.__setattr__(self, "_VaiTro__ten", ten)
        object.__setattr__(self, "_VaiTro__tap_quyen", frozenset(tap_quyen))

    ma = property(lambda self: self.__ma)
    ten = property(lambda self: self.__ten)
    tap_quyen = property(lambda self: self.__tap_quyen)

    def co_quyen(self, ma_quyen):
        return ma_quyen in self.tap_quyen
