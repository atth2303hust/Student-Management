"""Dịch vụ xác thực, đăng xuất và tự đăng ký tài khoản sinh viên (UC01)."""
import re

from src.model import LoiNghiepVu, SinhVien, TrangThaiSinhVien, bat_buoc
from src.services.DichVuCoBan import DichVuCoBan, ghi_nhat_ky, hien_tai, tao_ma
from src.services.BaoMat import bam_mat_khau, kiem_tra_mat_khau


class DichVuXacThuc(DichVuCoBan):
    def __init__(self, csdl, quan_ly_phien, *, cho_phep_tu_dang_ky=False):
        super().__init__(csdl, quan_ly_phien)
        self.cho_phep_tu_dang_ky = cho_phep_tu_dang_ky

    def _yeu_cau_bat_dang_ky(self):
        if not self.cho_phep_tu_dang_ky:
            raise LoiNghiepVu("Tự đăng ký chưa được bật. Vui lòng liên hệ quản trị viên.")

    def dang_nhap(self, ten_dang_nhap, mat_khau):
        if not isinstance(ten_dang_nhap, str) or not ten_dang_nhap.strip() or not isinstance(mat_khau, str) or not mat_khau:
            raise LoiNghiepVu("Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.")
        with self.csdl.mo_giao_dich() as gd:
            tai_khoan = gd.kho.tai_khoan(ten_dang_nhap.strip().lower())
            if not tai_khoan or not kiem_tra_mat_khau(mat_khau, tai_khoan.mat_khau_bam):
                raise LoiNghiepVu("Tên đăng nhập hoặc mật khẩu không đúng.")
            if not tai_khoan.duoc_dang_nhap():
                raise LoiNghiepVu("Tài khoản đã bị khóa.")
            nguoi = gd.kho.yeu_cau("person", id=tai_khoan.ma_nguoi)
            return self.quan_ly_phien.bat_dau(tai_khoan, nguoi["full_name"])

    def lua_chon_dang_ky(self):
        self._yeu_cau_bat_dang_ky()
        with self.csdl.mo_giao_dich() as gd:
            return {
                bang: sorted(
                    ({"id": dong["id"], "name": dong["name"]} for dong in gd.kho.tat_ca(bang)),
                    key=lambda dong: (dong["name"], dong["id"]),
                )
                for bang in ("program", "cohort")
            }

    def dang_ky_tai_khoan(self, ho_ten, ma_sinh_vien, ma_chuong_trinh, ma_khoa_hoc,
                          ten_dang_nhap, mat_khau, xac_nhan_mat_khau):
        self._yeu_cau_bat_dang_ky()
        ho_ten = bat_buoc(ho_ten, "Họ tên")
        ma_sinh_vien = bat_buoc(ma_sinh_vien, "Mã sinh viên")
        ten_dang_nhap = bat_buoc(ten_dang_nhap, "Tên đăng nhập").lower()
        if len(ho_ten) > 200:
            raise LoiNghiepVu("Họ tên không được vượt quá 200 ký tự.")
        if len(ma_sinh_vien) > 64:
            raise LoiNghiepVu("Mã sinh viên không được vượt quá 64 ký tự.")
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,63}", ten_dang_nhap):
            raise LoiNghiepVu("Tên đăng nhập phải có 3–64 ký tự: chữ cái không dấu, số, dấu chấm, gạch dưới hoặc gạch ngang.")
        if not isinstance(mat_khau, str) or not 8 <= len(mat_khau) <= 128:
            raise LoiNghiepVu("Mật khẩu phải có từ 8 đến 128 ký tự.")
        if mat_khau != xac_nhan_mat_khau:
            raise LoiNghiepVu("Mật khẩu xác nhận không khớp.")
        sinh_vien = SinhVien(tao_ma(), ho_ten, ma_sinh_vien, ma_chuong_trinh, ma_khoa_hoc, TrangThaiSinhVien.DANG_HOC)
        mat_khau_bam = bam_mat_khau(mat_khau)

        with self.csdl.mo_giao_dich(ghi=True) as gd:
            kho = gd.kho
            if kho.mot("account", username=ten_dang_nhap):
                raise LoiNghiepVu("Tên đăng nhập đã tồn tại.")
            if any(dong["student_code"].casefold() == sinh_vien.ma_sinh_vien.casefold() for dong in kho.tat_ca("student")):
                raise LoiNghiepVu("BR01: Mã sinh viên đã tồn tại. Vui lòng liên hệ quản trị viên nếu đã có hồ sơ.")
            kho.yeu_cau("program", id=sinh_vien.ma_chuong_trinh)
            kho.yeu_cau("cohort", id=sinh_vien.ma_khoa_hoc)
            kho.yeu_cau("role", id="STUDENT")
            ma_tai_khoan = tao_ma()
            kho.them("person", dict(id=sinh_vien.ma, full_name=sinh_vien.ho_ten))
            kho.them(
                "student",
                dict(
                    id=sinh_vien.ma,
                    student_code=sinh_vien.ma_sinh_vien,
                    program_id=sinh_vien.ma_chuong_trinh,
                    cohort_id=sinh_vien.ma_khoa_hoc,
                    status=sinh_vien.trang_thai.value,
                ),
            )
            kho.them(
                "account",
                dict(
                    id=ma_tai_khoan,
                    person_id=sinh_vien.ma,
                    username=ten_dang_nhap,
                    password_hash=mat_khau_bam,
                    is_locked=0,
                ),
            )
            kho.them("account_role", dict(account_id=ma_tai_khoan, role_id="STUDENT", scope="self"))
            kho.them(
                "audit_log",
                dict(
                    id=tao_ma(),
                    actor_id=ma_tai_khoan,
                    action="REGISTER_ACCOUNT",
                    target_type="account",
                    target_id=ma_tai_khoan,
                    occurred_at=hien_tai().isoformat(),
                    detail="STUDENT@self",
                ),
            )
        return ten_dang_nhap

    def dang_xuat(self, phien):
        self.quan_ly_phien.ket_thuc(phien)

    def doi_mat_khau(self, phien, mat_khau_cu, mat_khau_moi, xac_nhan_moi):
        if not isinstance(mat_khau_cu, str) or not mat_khau_cu:
            raise LoiNghiepVu("Vui lòng nhập mật khẩu hiện tại.")
        if not isinstance(mat_khau_moi, str) or not 8 <= len(mat_khau_moi) <= 128:
            raise LoiNghiepVu("Mật khẩu mới phải có từ 8 đến 128 ký tự.")
        if mat_khau_moi != xac_nhan_moi:
            raise LoiNghiepVu("Mật khẩu xác nhận không khớp.")
        if mat_khau_moi == mat_khau_cu:
            raise LoiNghiepVu("Mật khẩu mới phải khác mật khẩu hiện tại.")
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            kho = gd.kho
            self.quan_ly_phien.xac_thuc_phien(kho, phien)
            tk = kho.yeu_cau("account", id=phien.ma_tai_khoan)
            if not kiem_tra_mat_khau(mat_khau_cu, tk["password_hash"]):
                raise LoiNghiepVu("Mật khẩu hiện tại không chính xác.")
            kho.cap_nhat("account", {"password_hash": bam_mat_khau(mat_khau_moi)}, id=phien.ma_tai_khoan)
            ghi_nhat_ky(kho, phien, "CHANGE_PASSWORD", "account", phien.ma_tai_khoan)

    def lay_quyen(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            return self.quan_ly_phien.lay_quyen(gd.kho, phien)
