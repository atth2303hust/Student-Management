"""Khung giao diện chính và điều hướng các trang chức năng."""
import logging
import tkinter as tk
from tkinter import messagebox, ttk

from .CatalogPanel import CatalogPanel
from .EnrollmentPanel import EnrollmentPanel
from .ReportPanel import ReportPanel
from .SectionPanel import SectionPanel
from .StudentPanel import StudentPanel
from src.services.BaoMat import LoiHetPhien
from .AccountPanel import AccountPanel
from .GradePanel import GradePanel
from .LoginFrame import LoginFrame
from .NotificationPanel import NotificationPanel
from .StyleUtil import (
    FONT_CHU,
    FormModal,
    MAU_CHU,
    MAU_MO,
    MAU_NEN,
    MAU_NHAN,
    MAU_NHAN_DAM,
    MAU_THANH_BEN,
    MAU_TRANG,
    tao_nhan,
)
from .TranscriptPanel import TranscriptPanel


class DashboardFrame:
    def __init__(self, bo_dieu_khien, loai_csdl):
        self.bo_dieu_khien = bo_dieu_khien
        self.loai_csdl = loai_csdl
        self.cua_so = tk.Tk()
        self.cua_so.title("Hệ thống quản lý sinh viên")
        self.cua_so.geometry("1240x800")
        self.cua_so.minsize(980, 650)
        self.cua_so.configure(bg=MAU_NEN)
        self.cua_so.bind("<<SessionExpired>>", lambda _: self.dang_xuat())
        self.phien = None
        self.tap_quyen = {}
        self.man_hinh_dang_nhap = LoginFrame(self)
        self.man_hinh_sinh_vien = StudentPanel(self)
        self.man_hinh_lop = SectionPanel(self)
        self.man_hinh_dang_ky = EnrollmentPanel(self)
        self.man_hinh_bang_diem = TranscriptPanel(self)
        self.man_hinh_thong_bao = NotificationPanel(self)
        self.man_hinh_diem = GradePanel(self)
        self.man_hinh_danh_muc = CatalogPanel(self)
        self.man_hinh_bao_cao = ReportPanel(self)
        self.man_hinh_tai_khoan = AccountPanel(self)
        self.thiet_lap_giao_dien()
        self.man_hinh_dang_nhap.hien_thi()

    def thiet_lap_giao_dien(self):
        s = ttk.Style(self.cua_so)
        s.theme_use("clam")
        s.configure(".", font=(FONT_CHU, 10))
        s.configure("TFrame", background=MAU_TRANG)
        s.configure("TButton", padding=(12, 8), background="#e5eef0", foreground=MAU_CHU, borderwidth=0)
        s.map("TButton", background=[("active", "#d1e1e4")])
        s.configure("Accent.TButton", background=MAU_NHAN, foreground=MAU_TRANG)
        s.map("Accent.TButton", background=[("active", MAU_NHAN_DAM)], foreground=[("active", MAU_TRANG)])
        s.configure("Treeview", rowheight=35, background=MAU_TRANG, fieldbackground=MAU_TRANG, foreground=MAU_CHU, borderwidth=0)
        s.configure("Treeview.Heading", background="#dce8eb", foreground=MAU_CHU, font=(FONT_CHU, 10, "bold"), padding=8)
        s.map("Treeview", background=[("selected", "#c6e6e8")], foreground=[("selected", MAU_CHU)])
        s.configure("TEntry", padding=6)
        s.configure("TCombobox", padding=5)

    def chay(self):
        self.cua_so.mainloop()

    def xoa_man_hinh(self):
        for con in self.cua_so.winfo_children():
            con.destroy()

    def bao_ve(self, ham):
        def boc(*args):
            try:
                return ham(*args)
            except LoiHetPhien as exc:
                messagebox.showerror("Phiên làm việc", str(exc), parent=self.cua_so)
                self.dang_xuat()
            except Exception as exc:
                logging.debug("Thao tác thất bại", exc_info=True)
                messagebox.showerror("Không thể thực hiện", str(exc), parent=self.cua_so)

        return boc

    def hien_thi_khung_chinh(self):
        self.tap_quyen = self.bo_dieu_khien.xac_thuc.lay_quyen(self.phien)
        self.xoa_man_hinh()
        thanh_ben = tk.Frame(self.cua_so, width=220, bg=MAU_THANH_BEN)
        thanh_ben.pack(side="left", fill="y")
        thanh_ben.pack_propagate(False)
        tao_nhan(thanh_ben, "QUẢN LÝ SINH VIÊN", 12, MAU_TRANG, MAU_THANH_BEN, True).pack(anchor="w", padx=18, pady=(28, 30))
        self.dieu_huong = []
        cac_trang = [
            ("Tổng quan", self.trang_tong_quan, None),
            ("Hồ sơ sinh viên", self.man_hinh_sinh_vien.hien_thi, "profile.read"),
            ("Tra cứu lớp học", self.man_hinh_lop.hien_thi, "catalog.read"),
            ("Lớp đã đăng ký", self.man_hinh_dang_ky.hien_thi, "enrollment.write"),
            ("Bảng điểm", self.man_hinh_bang_diem.hien_thi, "transcript.read"),
            ("Thông báo", self.man_hinh_thong_bao.hien_thi, "notification.read"),
            ("Nhập / công bố điểm", self.man_hinh_diem.hien_thi, "grade.read"),
            ("Danh mục đào tạo", self.man_hinh_danh_muc.hien_thi, "catalog.write"),
            ("Báo cáo học vụ", self.man_hinh_bao_cao.hien_thi, "report.export"),
            ("Tài khoản và quyền", self.man_hinh_tai_khoan.hien_thi, "account.manage"),
            ("Nhật ký thao tác", self.man_hinh_tai_khoan.nhat_ky, "audit.read"),
        ]
        for ten, ham_mo, quyen in cac_trang:
            if quyen and quyen not in self.tap_quyen:
                continue
            nut_menu = tk.Button(
                thanh_ben,
                text=ten,
                font=(FONT_CHU, 11),
                bg=MAU_THANH_BEN,
                fg=MAU_TRANG,
                activebackground="#26525d",
                activeforeground=MAU_TRANG,
                relief="flat",
                bd=0,
                anchor="w",
                padx=22,
                pady=11,
                command=self.bao_ve(lambda t=ten, cb=ham_mo: self.mo_trang(t, cb)),
            )
            nut_menu.pack(fill="x")
            self.dieu_huong.append((ten, nut_menu))
        tk.Button(
            thanh_ben,
            text="Đăng xuất",
            bg="#254d59",
            fg=MAU_TRANG,
            relief="flat",
            font=(FONT_CHU, 11),
            padx=22,
            pady=13,
            anchor="w",
            command=self.bao_ve(self.dang_xuat),
        ).pack(side="bottom", fill="x")
        tao_nhan(thanh_ben, self.loai_csdl, 9, "#a9c5cb", MAU_THANH_BEN).pack(side="bottom", anchor="w", padx=22, pady=12)

        ben_phai = tk.Frame(self.cua_so, bg=MAU_NEN)
        ben_phai.pack(side="left", fill="both", expand=True)
        dau_trang = tk.Frame(ben_phai, bg=MAU_TRANG, padx=23, pady=14)
        dau_trang.pack(fill="x")
        tao_nhan(dau_trang, "HỆ THỐNG HỌC VỤ", 12, in_dam=True).pack(side="left")
        ttk.Button(dau_trang, text="Đổi mật khẩu", command=self.bao_ve(self.mo_doi_mat_khau)).pack(side="right", padx=(12, 0))
        tao_nhan(dau_trang, f"{self.phien.ho_ten}  •  {self.phien.ten_dang_nhap}", 11, MAU_MO).pack(side="right")
        self.vung_noi_dung = tk.Frame(ben_phai, bg=MAU_NEN, padx=24, pady=20)
        self.vung_noi_dung.pack(fill="both", expand=True)
        self.mo_trang("Tổng quan", self.trang_tong_quan)

    def dang_xuat(self):
        self.bo_dieu_khien.xac_thuc.dang_xuat(self.phien)
        self.phien = None
        self.man_hinh_dang_nhap.hien_thi()

    def mo_trang(self, tieu_de, ham_hien_thi):
        self.tap_quyen = self.bo_dieu_khien.xac_thuc.lay_quyen(self.phien)
        self.trang_hien_tai = (tieu_de, ham_hien_thi)
        for con in self.vung_noi_dung.winfo_children():
            con.destroy()
        for ten, nut_menu in self.dieu_huong:
            nut_menu.configure(bg=MAU_NHAN_DAM if ten == tieu_de else MAU_THANH_BEN)
        tao_nhan(self.vung_noi_dung, tieu_de, 23, MAU_CHU, MAU_NEN, True).pack(anchor="w", pady=(0, 12))
        self.the_noi_dung = tk.Frame(self.vung_noi_dung, bg=MAU_TRANG, padx=18, pady=18)
        self.the_noi_dung.pack(fill="both", expand=True)
        ham_hien_thi()

    def lam_moi(self):
        self.mo_trang(*self.trang_hien_tai)

    def thanh_cong_cu(self, chu_thich=""):
        hang = tk.Frame(self.the_noi_dung, bg=MAU_TRANG)
        hang.pack(fill="x")
        if chu_thich:
            tao_nhan(hang, chu_thich, 11, MAU_MO).pack(side="left", padx=(0, 8))
        return hang

    def nut(self, cha, nhan, ham, noi_bat=False):
        b = ttk.Button(cha, text=nhan, command=self.bao_ve(ham), style="Accent.TButton" if noi_bat else "TButton")
        b.pack(side="left", padx=(0, 8))
        return b

    def bo_loc(self, cha, tieu_de, mac_dinh="", danh_sach=None):
        tao_nhan(cha, tieu_de, 10).pack(side="left", padx=(0, 5))
        bien = tk.StringVar(value=mac_dinh)
        o_nhap = (
            ttk.Combobox(cha, textvariable=bien, values=danh_sach, width=17, state="readonly")
            if danh_sach
            else ttk.Entry(cha, textvariable=bien, width=20)
        )
        o_nhap.pack(side="left", padx=(0, 12))
        return bien

    def mo_doi_mat_khau(self):
        def luu(d):
            self.bo_dieu_khien.xac_thuc.doi_mat_khau(
                self.phien,
                d["old_password"],
                d["new_password"],
                d["confirm_password"],
            )
            messagebox.showinfo("Thành công", "Đã cập nhật mật khẩu mới thành công.", parent=self.cua_so)

        FormModal(
            self.cua_so,
            "Đổi mật khẩu cá nhân",
            [
                ("old_password", "Mật khẩu hiện tại"),
                ("new_password", "Mật khẩu mới (8–128 ký tự)"),
                ("confirm_password", "Nhập lại mật khẩu mới"),
            ],
            luu,
            truong_mat=("old_password", "new_password", "confirm_password"),
            nhan_nut="Cập nhật mật khẩu",
        )

    def _lay_chi_so_tong_quan(self):
        chi_so = []
        dk = self.bo_dieu_khien
        if "self" in self.tap_quyen.get("transcript.read", ()):
            bd = dk.bang_diem.xem_bang_diem(self.phien, self.phien.ma_nguoi)
            gpa = bd.tinh_gpa()
            chi_so.append(("GPA tích lũy", f"{gpa:.2f}" if gpa is not None else "--"))
            chi_so.append(("Tín chỉ tích lũy", str(bd.tin_chi_tich_luy())))
        if "enrollment.write" in self.tap_quyen:
            dang_hoc = [x for x in dk.dang_ky.danh_sach_dang_ky(self.phien) if x["status"] == "ACTIVE"]
            chi_so.append(("Lớp đang học", str(len(dang_hoc))))
        if "notification.read" in self.tap_quyen:
            tb = dk.sinh_vien.danh_sach_thong_bao(self.phien)
            chi_so.append(("Thông báo học vụ", str(len(tb))))
        if "profile.read" in self.tap_quyen and "self" not in self.tap_quyen.get("profile.read", ()):
            chi_so.append(("Hồ sơ phạm vi", str(len(dk.sinh_vien.danh_sach_sinh_vien(self.phien)))))
        if "catalog.read" in self.tap_quyen and "enrollment.write" not in self.tap_quyen:
            ds_lop = dk.lop_hoc_phan.tim_lop_hoc_phan(self.phien)
            chi_so.append(("Lớp học phần", str(len(ds_lop))))
        if "account.manage" in self.tap_quyen:
            chi_so.append(("Tài khoản quản lý", str(len(dk.tai_khoan.danh_sach_tai_khoan(self.phien)))))
        if "audit.read" in self.tap_quyen:
            chi_so.append(("Bản ghi nhật ký", str(len(dk.tai_khoan.danh_sach_nhat_ky(self.phien)))))
        return chi_so[:4]

    def trang_tong_quan(self):
        tao_nhan(self.the_noi_dung, f"Xin chào, {self.phien.ho_ten}", 23, in_dam=True).pack(anchor="w", pady=(2, 6))
        tao_nhan(
            self.the_noi_dung,
            "Bảng điều khiển học vụ theo quyền hạn & phạm vi phiên làm việc. Bấm tiêu đề cột trên mọi bảng để sắp xếp.",
            11,
            MAU_MO,
        ).pack(anchor="w", pady=(0, 18))

        chi_so = self._lay_chi_so_tong_quan()
        if chi_so:
            khung_kpi = tk.Frame(self.the_noi_dung, bg=MAU_TRANG)
            khung_kpi.pack(fill="x", pady=(0, 18))
            for idx, (nhan_kpi, gia_tri) in enumerate(chi_so):
                the = tk.Frame(khung_kpi, bg="#e6f3f4", padx=20, pady=14)
                the.grid(row=0, column=idx, padx=(0, 12), sticky="ew")
                khung_kpi.grid_columnconfigure(idx, weight=1)
                tao_nhan(the, nhan_kpi, 10, MAU_MO, "#e6f3f4").pack(anchor="w")
                tao_nhan(the, gia_tri, 21, MAU_NHAN_DAM, "#e6f3f4", True).pack(anchor="w", pady=(3, 0))

        cac_muc = [
            ("Quản lý hồ sơ", "Theo dõi thông tin cá nhân và chương trình đào tạo.", "profile.read", "Hồ sơ sinh viên", self.man_hinh_sinh_vien.hien_thi),
            ("Đăng ký học phần", "Kiểm tra điều kiện đăng ký, tiên quyết, lịch và sức chứa.", "enrollment.write", "Tra cứu lớp học", self.man_hinh_lop.hien_thi),
            ("Kết quả học tập", "Xem điểm đã công bố, tín chỉ tích lũy và GPA hệ 4.", "transcript.read", "Bảng điểm", self.man_hinh_bang_diem.hien_thi),
            ("Quản lý điểm", "Lưu điểm nháp, đề nghị hoặc công bố theo quyền & phạm vi.", "grade.read", "Nhập / công bố điểm", self.man_hinh_diem.hien_thi),
            ("Danh mục đào tạo", "Quản lý khoa, bộ môn, học phần, học kỳ và mở lớp học phần.", "catalog.write", "Danh mục đào tạo", self.man_hinh_danh_muc.hien_thi),
            ("Báo cáo học vụ", "Thống kê học vụ theo kỳ/khoa/lớp và xuất CSV hoặc PDF tiếng Việt.", "report.export", "Báo cáo học vụ", self.man_hinh_bao_cao.hien_thi),
            ("Quản trị tài khoản", "Quản lý tài khoản, vai trò @ phạm vi và tra cứu nhật ký hệ thống.", "account.manage", "Tài khoản và quyền", self.man_hinh_tai_khoan.hien_thi),
        ]
        for tieu_de, mo_ta, quyen, ten_trang, ham_mo in cac_muc:
            if quyen not in self.tap_quyen:
                continue
            hang = tk.Frame(self.the_noi_dung, bg="#edf5f5", padx=16, pady=12, cursor="hand2")
            hang.pack(fill="x", pady=4)
            lbl1 = tao_nhan(hang, tieu_de + "  →", 13, MAU_NHAN_DAM, "#edf5f5", True)
            lbl1.pack(anchor="w")
            lbl2 = tao_nhan(hang, mo_ta, 11, MAU_MO, "#edf5f5")
            lbl2.pack(anchor="w", pady=(3, 0))
            chuyen = self.bao_ve(lambda _e=None, t=ten_trang, cb=ham_mo: self.mo_trang(t, cb))
            for w in (hang, lbl1, lbl2):
                w.bind("<Button-1>", chuyen)
