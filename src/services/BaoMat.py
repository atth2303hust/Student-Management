"""Xác thực, phiên làm việc và kiểm tra phân quyền theo phạm vi."""
import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta

from src.model import LoiNghiepVu
from src.model import Quyen, VaiTro

QUYEN_MAC_DINH = {
    "STUDENT": ("profile.read", "catalog.read", "enrollment.write", "transcript.read", "notification.read"),
    "LECTURER": ("catalog.read", "grade.read", "grade.write", "grade.request"),
    "REGISTRAR": (
        "profile.read", "profile.write", "catalog.read", "catalog.write",
        "grade.read", "grade.publish", "report.export", "transcript.read",
    ),
    "ADMIN": ("account.manage", "audit.read"),
}

TEN_VAI_TRO = {
    "STUDENT": "Sinh viên",
    "LECTURER": "Giảng viên",
    "REGISTRAR": "Cán bộ đào tạo",
    "ADMIN": "Quản trị viên",
}


def bam_mat_khau(mat_khau):
    if len(mat_khau) < 8:
        raise LoiNghiepVu("Mật khẩu phải có ít nhất 8 ký tự.")
    muoi = secrets.token_hex(16)
    ma_bam = hashlib.pbkdf2_hmac("sha256", mat_khau.encode(), bytes.fromhex(muoi), 240000).hex()
    return f"pbkdf2_sha256$240000${muoi}${ma_bam}"


def kiem_tra_mat_khau(mat_khau, chuoi_bam):
    try:
        thuat_toan, so_vong, muoi, ma_bam = chuoi_bam.split("$")
        if thuat_toan != "pbkdf2_sha256":
            return False
        thuc_te = hashlib.pbkdf2_hmac("sha256", mat_khau.encode(), bytes.fromhex(muoi), int(so_vong)).hex()
        return hmac.compare_digest(thuc_te, ma_bam)
    except (ValueError, TypeError):
        return False


@dataclass(frozen=True)
class PhienLamViec:
    ma_token: str
    ma_tai_khoan: str
    ma_nguoi: str
    ten_dang_nhap: str
    ho_ten: str
    het_han: datetime


class LoiHetPhien(LoiNghiepVu):
    """Phiên không còn hiệu lực; giao diện quay về màn hình đăng nhập."""


class QuanLyPhien:
    def __init__(self):
        self.__dang_hoat_dong = {}

    def bat_dau(self, tai_khoan, ho_ten):
        phien = PhienLamViec(
            secrets.token_urlsafe(32),
            tai_khoan.ma,
            tai_khoan.ma_nguoi,
            tai_khoan.ten_dang_nhap,
            ho_ten,
            datetime.now() + timedelta(hours=8),
        )
        self.__dang_hoat_dong[phien.ma_token] = phien
        return phien

    def ket_thuc(self, phien):
        if phien is not None:
            self.__dang_hoat_dong.pop(phien.ma_token, None)

    def xac_thuc_phien(self, kho, phien):
        if (
            not phien
            or self.__dang_hoat_dong.get(phien.ma_token) != phien
            or datetime.now() >= phien.het_han
        ):
            raise LoiHetPhien("Phiên đã hết hiệu lực. Vui lòng đăng nhập lại.")
        tai_khoan = kho.mot("account", id=phien.ma_tai_khoan)
        if not tai_khoan or tai_khoan["is_locked"]:
            raise LoiHetPhien("Tài khoản đã bị khóa hoặc không còn tồn tại.")

    def lay_quyen(self, kho, phien):
        self.xac_thuc_phien(kho, phien)
        tap_cap_quyen = {}
        for gan_quyen in kho.tat_ca("account_role", account_id=phien.ma_tai_khoan):
            pham_vi = gan_quyen["scope"]
            if gan_quyen["role_id"] == "LECTURER" and pham_vi.startswith("section:"):
                lop = kho.mot("section", id=pham_vi.split(":", 1)[1])
                if not lop or lop["lecturer_id"] != phien.ma_nguoi:
                    continue
            du_lieu_vai_tro = kho.yeu_cau("role", id=gan_quyen["role_id"])
            tap_quyen = frozenset(
                Quyen(
                    ma=kho.yeu_cau("permission", id=dong["permission_id"])["id"],
                    ma_hanh_dong=kho.yeu_cau("permission", id=dong["permission_id"])["code"],
                ).ma_hanh_dong
                for dong in kho.tat_ca("role_permission", role_id=gan_quyen["role_id"])
            )
            vai_tro = VaiTro(du_lieu_vai_tro["id"], du_lieu_vai_tro["name"], tap_quyen)
            for ma_quyen in vai_tro.tap_quyen:
                tap_cap_quyen.setdefault(ma_quyen, set()).add(pham_vi)
        return tap_cap_quyen

    def kiem_tra_quyen(self, kho, phien, hanh_dong, *, ma_sinh_vien=None, ma_giang_vien=None, ma_khoa=None, ma_lop=None):
        pham_vi_co = self.lay_quyen(kho, phien).get(hanh_dong, set())
        if (
            "all" in pham_vi_co
            or ("self" in pham_vi_co and ma_sinh_vien == phien.ma_nguoi)
            or ("assigned" in pham_vi_co and ma_giang_vien == phien.ma_nguoi)
            or (ma_khoa is not None and f"faculty:{ma_khoa}" in pham_vi_co)
            or (ma_lop is not None and f"section:{ma_lop}" in pham_vi_co)
        ):
            return
        raise LoiNghiepVu("BR12: Bạn không có quyền thực hiện thao tác trên dữ liệu này.")


def khoa_cua_sinh_vien(kho, ma_sinh_vien):
    sv = kho.yeu_cau("student", id=ma_sinh_vien)
    chuong_trinh = kho.yeu_cau("program", id=sv["program_id"])
    return kho.yeu_cau("department", id=chuong_trinh["department_id"])["faculty_id"]


def khoa_cua_hoc_phan(kho, ma_hoc_phan):
    hp = kho.yeu_cau("course", id=ma_hoc_phan)
    return kho.yeu_cau("department", id=hp["department_id"])["faculty_id"]


class BaoMat:
    QUYEN_MAC_DINH = QUYEN_MAC_DINH
    TEN_VAI_TRO = TEN_VAI_TRO
    PhienLamViec = PhienLamViec
    QuanLyPhien = QuanLyPhien
    bam_mat_khau = staticmethod(bam_mat_khau)
    kiem_tra_mat_khau = staticmethod(kiem_tra_mat_khau)
    khoa_cua_sinh_vien = staticmethod(khoa_cua_sinh_vien)
    khoa_cua_hoc_phan = staticmethod(khoa_cua_hoc_phan)
