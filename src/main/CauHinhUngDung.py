# MSSV: 202418898 | Họ tên: Nguyễn Trung Hiếu
"""Lắp ghép các thành phần controller, service, policy, observer của hai thành viên."""
from types import SimpleNamespace

from src.controller import (
    QuanLyBaoCao,
    QuanLyDangKy,
    QuanLyDanhMuc,
    QuanLyLopHocPhan,
    QuanLySinhVien,
)
from src.services.CsvExporter import NhaMayCsv
from src.services.DichVuBaoCao import DichVuBaoCao
from src.services.DichVuDangKy import DichVuDangKy
from src.services.DichVuDanhMuc import DichVuDanhMuc
from src.services.DichVuSinhVien import DichVuSinhVien
from src.services.PdfExporter import NhaMayPdf

from src.controller import QuanLyBangDiem, QuanLyDiem, QuanLyTaiKhoan, QuanLyXacThuc
from src.services.BaoMat import QuanLyPhien
from src.services.ChinhSachTinhDiem import ChinhSachDatKhongDat, ChinhSachThuong
from src.services.DichVuBangDiem import DichVuBangDiem
from src.services.DichVuDiem import BoXuLyThongBao, BoXuLyTienDo, DichVuDiem
from src.services.DichVuPhanQuyen import DichVuPhanQuyen
from src.services.DichVuXacThuc import DichVuXacThuc
from src.services.SuKienCongBoDiem import KenhSuKien, SuKienCongBoDiem


class CauHinhUngDung:
    @staticmethod
    def khoi_tao(csdl, *, cho_phep_tu_dang_ky=None):
        return khoi_tao_ung_dung(csdl, cho_phep_tu_dang_ky=cho_phep_tu_dang_ky)


def khoi_tao_ung_dung(csdl, *, cho_phep_tu_dang_ky=None):
    if cho_phep_tu_dang_ky is None:
        cho_phep_tu_dang_ky = csdl.loai_csdl == "sqlite"
    quan_ly_phien = QuanLyPhien()
    dich_vu_phan_quyen = DichVuPhanQuyen(csdl, quan_ly_phien)
    kenh_su_kien = KenhSuKien()
    kenh_su_kien.dang_ky(SuKienCongBoDiem, BoXuLyThongBao(csdl))
    kenh_su_kien.dang_ky(SuKienCongBoDiem, BoXuLyTienDo(csdl))
    dich_vu_danh_muc = DichVuDanhMuc(csdl, quan_ly_phien, dich_vu_phan_quyen)
    dich_vu_diem = DichVuDiem(
        csdl,
        quan_ly_phien,
        {"REGULAR": ChinhSachThuong(), "PASS_FAIL": ChinhSachDatKhongDat()},
        kenh_su_kien,
        dich_vu_phan_quyen,
    )
    dich_vu_diem.phuc_hoi_su_kien()
    return SimpleNamespace(
        xac_thuc=QuanLyXacThuc(DichVuXacThuc(csdl, quan_ly_phien, cho_phep_tu_dang_ky=cho_phep_tu_dang_ky)),
        sinh_vien=QuanLySinhVien(DichVuSinhVien(csdl, quan_ly_phien, dich_vu_phan_quyen)),
        lop_hoc_phan=QuanLyLopHocPhan(dich_vu_danh_muc),
        danh_muc=QuanLyDanhMuc(dich_vu_danh_muc),
        dang_ky=QuanLyDangKy(DichVuDangKy(csdl, quan_ly_phien, dich_vu_phan_quyen)),
        bang_diem=QuanLyBangDiem(DichVuBangDiem(csdl, quan_ly_phien, dich_vu_phan_quyen)),
        diem=QuanLyDiem(dich_vu_diem),
        bao_cao=QuanLyBaoCao(
            DichVuBaoCao(csdl, quan_ly_phien, {"csv": NhaMayCsv(), "pdf": NhaMayPdf()}, dich_vu_phan_quyen)
        ),
        tai_khoan=QuanLyTaiKhoan(dich_vu_phan_quyen),
    )
