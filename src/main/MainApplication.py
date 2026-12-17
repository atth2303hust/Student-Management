"""Điểm vào chính của chương trình (MainApplication)."""
import argparse
import getpass
import logging

from src.database import KetNoiCSDL
from src.services.KhoiTaoDuLieu import khoi_tao_du_lieu_mau, khoi_tao_quan_tri
from .CauHinhUngDung import khoi_tao_ung_dung


class MainApplication:
    @staticmethod
    def chay():
        phan_tich = argparse.ArgumentParser(description="Hệ thống quản lý sinh viên")
        phan_tich.add_argument("--mysql", action="store_true", help="Dùng máy chủ MySQL")
        phan_tich.add_argument("--seed-demo", action="store_true", help="Khởi tạo dữ liệu minh họa nếu CSDL rỗng")
        phan_tich.add_argument("--db", help="Đường dẫn SQLite riêng")
        phan_tich.add_argument("--init-admin", action="store_true", help="Tạo admin trên CSDL rỗng")
        phan_tich.add_argument(
            "--allow-self-registration",
            action="store_true",
            help="Cho phép tự đăng ký sinh viên trên MySQL thử nghiệm",
        )
        tham_so = phan_tich.parse_args()
        logging.basicConfig(level=logging.INFO)
        csdl = KetNoiCSDL("mysql" if tham_so.mysql else "sqlite", tham_so.db)
        try:
            csdl.khoi_tao()
            if tham_so.init_admin:
                ten_dn = input("Tên đăng nhập quản trị: ").strip()
                if not ten_dn:
                    raise ValueError("Tên đăng nhập không được rỗng.")
                mat_khau = getpass.getpass("Mật khẩu: ")
                khoi_tao_quan_tri(csdl, ten_dn, mat_khau, "Quản trị hệ thống")
                print("Đã tạo quản trị viên.")
                return
            if tham_so.seed_demo or not tham_so.mysql:
                khoi_tao_du_lieu_mau(csdl)
            from src.view.DashboardFrame import DashboardFrame

            bo_dieu_khien = khoi_tao_ung_dung(
                csdl,
                cho_phep_tu_dang_ky=not tham_so.mysql or tham_so.allow_self_registration,
            )
            DashboardFrame(bo_dieu_khien, "MySQL" if tham_so.mysql else "SQLite · Demo").chay()
        except Exception as exc:
            logging.exception("Không thể khởi động ứng dụng")
            print(f"Lỗi: {exc}")
            raise SystemExit(1) from exc


def main():
    MainApplication.chay()


if __name__ == "__main__":
    main()
