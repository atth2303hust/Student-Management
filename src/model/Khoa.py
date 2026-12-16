"""Thực thể Khoa."""
from dataclasses import dataclass


@dataclass(frozen=True, init=False)
class Khoa:
    __ma: str
    __ten: str

    def __init__(self, ma: str, ten: str):
        object.__setattr__(self, "_Khoa__ma", ma)
        object.__setattr__(self, "_Khoa__ten", ten)

    ma = property(lambda self: self.__ma)
    ten = property(lambda self: self.__ten)

    def lay_ten(self):
        return self.ten
