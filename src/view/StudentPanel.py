"""Màn hình quản lý hồ sơ sinh viên (UC02)."""
from tkinter import messagebox

from src.view.StyleUtil import FormModal, KhungCoBan, dong_dang_chon, tao_bang


class StudentPanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        cac_dong = ud.bo_dieu_khien.sinh_vien.danh_sach_sinh_vien(ud.phien)
        thanh_cong_cu = ud.thanh_cong_cu(f"{len(cac_dong)} hồ sơ được truy cập")
        cot = [
            ("student_code", "MSSV", 110),
            ("full_name", "Họ và tên", 220),
            ("program", "Chương trình", 175),
            ("cohort", "Khóa", 110),
            ("status", "Trạng thái", 120),
        ]
        bang = tao_bang(ud.the_noi_dung, cot, cac_dong)

        def xem_chi_tiet():
            dong = dong_dang_chon(bang)
            messagebox.showinfo(
                "Hồ sơ sinh viên",
                "\n".join([f"{h}: {dong[k]}" for k, h, _ in cot]),
                parent=ud.cua_so,
            )

        ud.nut(thanh_cong_cu, "Xem hồ sơ", xem_chi_tiet)
        if "profile.write" in ud.tap_quyen:
            def sua_hoac_them(tao_moi=False):
                dong = {} if tao_moi else dong_dang_chon(bang)
                tham_chieu = ud.bo_dieu_khien.danh_muc.lay_tham_chieu(ud.phien)
                cac_truong = [
                    ("student_code", "Mã sinh viên"),
                    ("full_name", "Họ và tên"),
                    ("program_id", "Chương trình"),
                    ("cohort_id", "Khóa"),
                    ("status", "Trạng thái"),
                ]

                def luu(du_lieu):
                    if tao_moi:
                        ud.bo_dieu_khien.sinh_vien.them_sinh_vien(ud.phien, du_lieu)
                    else:
                        ud.bo_dieu_khien.sinh_vien.cap_nhat_ho_so(ud.phien, dong["id"], du_lieu)
                    ud.lam_moi()

                FormModal(
                    ud.cua_so,
                    "Thêm hồ sơ" if tao_moi else "Cập nhật hồ sơ",
                    cac_truong,
                    luu,
                    {**dong, "status": dong.get("status", "ACTIVE")},
                    {
                        "program_id": [x["id"] for x in tham_chieu["program"]],
                        "cohort_id": [x["id"] for x in tham_chieu["cohort"]],
                        "status": ["ACTIVE", "SUSPENDED", "LOCKED"],
                    },
                )

            ud.nut(thanh_cong_cu, "Thêm sinh viên", lambda: sua_hoac_them(True), True)
            ud.nut(thanh_cong_cu, "Cập nhật", sua_hoac_them)
