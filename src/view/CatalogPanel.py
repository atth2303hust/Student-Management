"""Màn hình quản lý danh mục đào tạo và mở lớp học phần (UC08)."""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

from src.model import LichHoc
from src.view.StyleUtil import FormModal, KhungCoBan, MAU_TRANG, dong_dang_chon, tao_bang

TRUONG_DANH_MUC = {
    "faculty": ("Khoa", [("id", "Mã khoa"), ("name", "Tên khoa")]),
    "department": ("Bộ môn", [("id", "Mã bộ môn"), ("name", "Tên"), ("faculty_id", "Mã khoa")]),
    "program": ("Chương trình", [("id", "Mã chương trình"), ("name", "Tên"), ("department_id", "Mã bộ môn")]),
    "cohort": ("Khóa tuyển sinh", [("id", "Mã khóa"), ("name", "Tên"), ("entry_year", "Năm nhập học")]),
    "course": (
        "Học phần",
        [
            ("id", "Mã học phần"),
            ("name", "Tên"),
            ("credits", "Tín chỉ"),
            ("department_id", "Mã bộ môn"),
            ("policy", "Chính sách"),
            ("prerequisites", "Môn tiên quyết (mã, cách bởi dấu phẩy)"),
        ],
    ),
    "term": (
        "Học kỳ",
        [
            ("id", "Mã kỳ"),
            ("name", "Tên"),
            ("enroll_from", "Mở đăng ký (YYYY-MM-DD HH:MM)"),
            ("enroll_to", "Đóng đăng ký (YYYY-MM-DD HH:MM)"),
            ("withdraw_until", "Hạn rút (YYYY-MM-DD HH:MM)"),
            ("max_credits", "Giới hạn tín chỉ"),
        ],
    ),
}


class CatalogPanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        tham_chieu = ud.bo_dieu_khien.danh_muc.lay_tham_chieu(ud.phien)
        thanh_loc = ud.thanh_cong_cu()
        loai = ud.bo_loc(thanh_loc, "Danh mục", "Học phần", [v[0] for v in TRUONG_DANH_MUC.values()])
        khung_bang = tk.Frame(ud.the_noi_dung, bg=MAU_TRANG)

        def lay_ma_bang():
            return next(k for k, v in TRUONG_DANH_MUC.items() if v[0] == loai.get())

        def tai_du_lieu():
            nonlocal tham_chieu
            tham_chieu = ud.bo_dieu_khien.danh_muc.lay_tham_chieu(ud.phien)
            for con in khung_bang.winfo_children():
                con.destroy()
            bang = lay_ma_bang()
            cac_truong = TRUONG_DANH_MUC[bang][1]
            cac_dong = tham_chieu[bang]
            if bang == "course":
                cac_dong = [
                    {
                        **r,
                        "prerequisites": ", ".join(
                            p["prerequisite_id"] for p in tham_chieu["course_prerequisite"] if p["course_id"] == r["id"]
                        ),
                    }
                    for r in cac_dong
                ]
            ud.bang_danh_muc = tao_bang(khung_bang, [(k, h, 200 if k == "name" else 145) for k, h in cac_truong], cac_dong)

        def sua_hoac_them(tao_moi=False):
            bang = lay_ma_bang()
            gia_tri = {} if tao_moi else dong_dang_chon(ud.bang_danh_muc)
            cac_truong = TRUONG_DANH_MUC[bang][1]
            lua_chon = {
                "faculty_id": [r["id"] for r in tham_chieu["faculty"]],
                "department_id": [r["id"] for r in tham_chieu["department"]],
                "policy": ["REGULAR", "PASS_FAIL"],
            }

            def luu(du_lieu):
                for truong in ("credits", "entry_year", "max_credits"):
                    if truong in du_lieu:
                        du_lieu[truong] = int(du_lieu[truong])
                for truong in ("enroll_from", "enroll_to", "withdraw_until"):
                    if truong in du_lieu:
                        du_lieu[truong] = datetime.fromisoformat(du_lieu[truong])
                if bang == "course":
                    du_lieu["prerequisite_ids"] = tuple(x.strip() for x in du_lieu.pop("prerequisites").split(",") if x.strip())
                ud.bo_dieu_khien.danh_muc.cap_nhat_danh_muc(ud.phien, bang, du_lieu, tao_moi=tao_moi)
                tai_du_lieu()

            FormModal(
                ud.cua_so,
                "Thêm danh mục" if tao_moi else "Cập nhật danh mục",
                cac_truong,
                luu,
                gia_tri,
                lua_chon,
                chi_doc=() if tao_moi else ("id",),
            )

        ud.nut(thanh_loc, "Tải", tai_du_lieu)
        ud.nut(thanh_loc, "Thêm", lambda: sua_hoac_them(True))
        ud.nut(thanh_loc, "Sửa", sua_hoac_them)

        def gan_mon_chuong_trinh():
            FormModal(
                ud.cua_so,
                "Học phần trong chương trình",
                [("program_id", "Chương trình"), ("course_id", "Học phần"), ("required", "Bắt buộc")],
                lambda d: ud.bo_dieu_khien.danh_muc.gan_mon_chuong_trinh(
                    ud.phien, d["program_id"], d["course_id"], d["required"] == "Có"
                ),
                lua_chon={
                    "program_id": [x["id"] for x in tham_chieu["program"]],
                    "course_id": [x["id"] for x in tham_chieu["course"]],
                    "required": ["Có", "Không"],
                },
            )

        thanh_phu = ud.thanh_cong_cu()
        thanh_phu.pack_configure(pady=(8, 0))
        ud.nut(thanh_phu, "Chương trình - HP", gan_mon_chuong_trinh)

        def them_giang_vien():
            FormModal(
                ud.cua_so,
                "Thêm giảng viên",
                [("code", "Mã giảng viên"), ("name", "Họ tên"), ("department", "Bộ môn")],
                lambda d: ud.bo_dieu_khien.danh_muc.them_giang_vien(ud.phien, d["code"], d["name"], d["department"]),
                lua_chon={"department": [r["id"] for r in tham_chieu["department"]]},
            )

        ud.nut(thanh_phu, "Thêm giảng viên", them_giang_vien)

        def mo_lop():
            ds_gv = ud.bo_dieu_khien.danh_muc.danh_sach_giang_vien(ud.phien)
            cac_truong = [
                ("id", "Mã lớp"),
                ("course_id", "Học phần"),
                ("term_id", "Học kỳ"),
                ("lecturer_id", "Giảng viên"),
                ("capacity", "Sức chứa"),
                ("slots", "Lịch: thứ,start,end,phòng | ..."),
                ("components", "Điểm: tên,trọng số,thang | ..."),
            ]

            def sang_phut(gia_tri):
                gio, phut = map(int, gia_tri.split(":"))
                if not 0 <= phut < 60 or not 0 <= gio <= 24 or (gio == 24 and phut):
                    raise ValueError("Giờ không hợp lệ.")
                return gio * 60 + phut

            def luu(d):
                ca_hoc = []
                for chuoi in d["slots"].split("|"):
                    thu, bd, kt, phong = [x.strip() for x in chuoi.split(",")]
                    ca_hoc.append(LichHoc(int(thu), sang_phut(bd), sang_phut(kt), phong))
                thanh_phan = []
                for chuoi in d["components"].split("|"):
                    ten, trong_so, toi_da = [x.strip() for x in chuoi.split(",")]
                    thanh_phan.append((ten, float(trong_so), float(toi_da)))
                ud.bo_dieu_khien.danh_muc.mo_lop_hoc_phan(
                    ud.phien,
                    d["course_id"],
                    d["term_id"],
                    dict(id=d["id"], lecturer_id=d["lecturer_id"], capacity=int(d["capacity"]), schedule=ca_hoc, components=thanh_phan),
                )
                messagebox.showinfo("Thành công", "Đã mở lớp học phần.", parent=ud.cua_so)

            FormModal(
                ud.cua_so,
                "Mở lớp học phần",
                cac_truong,
                luu,
                mac_dinh=dict(capacity=40, slots="6,08:00,10:30,D3-205", components="Giữa kỳ,0.4,10 | Cuối kỳ,0.6,10"),
                lua_chon={
                    "course_id": [x["id"] for x in tham_chieu["course"]],
                    "term_id": [x["id"] for x in tham_chieu["term"]],
                    "lecturer_id": [gv.ma for gv in ds_gv],
                },
            )

        ud.nut(thanh_phu, "Mở lớp", mo_lop, True)
        khung_bang.pack(fill="both", expand=True)
        loai.trace_add("write", ud.bao_ve(lambda *_: tai_du_lieu()))
        tai_du_lieu()
