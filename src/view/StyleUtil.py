"""Tiện ích giao diện, màu sắc, bảng và biểu mẫu Tkinter dùng chung."""
import tkinter as tk
from tkinter import messagebox, ttk

from src.services.BaoMat import LoiHetPhien

MAU_NEN = "#f0f4f5"
MAU_TRANG = "#ffffff"
MAU_THANH_BEN = "#173743"
MAU_NHAN = "#087f8c"
MAU_NHAN_DAM = "#09636b"
MAU_CHU = "#152f3c"
MAU_MO = "#57717b"
FONT_CHU = "Segoe UI"


def tao_nhan(cha, noi_dung, co_chu=11, mau_chu=MAU_CHU, mau_nen=MAU_TRANG, in_dam=False, **tham_so):
    return tk.Label(
        cha,
        text=noi_dung,
        font=(FONT_CHU, co_chu, "bold" if in_dam else "normal"),
        bg=mau_nen,
        fg=mau_chu,
        anchor="w",
        **tham_so,
    )


def dong_dang_chon(bang):
    lua_chon = bang.selection()
    if not lua_chon:
        raise ValueError("Vui lòng chọn một dòng trong bảng.")
    return bang._ban_ghi[lua_chon[0]]


def _khoa_sap_xep(gia_tri):
    chuoi = "" if gia_tri is None else str(gia_tri).strip()
    try:
        return (0, float(chuoi))
    except ValueError:
        return (1, chuoi.casefold())


def sap_xep_bang(bang, ma_cot, giam_dan=False):
    cac_muc = [(bang.set(ma_dong, ma_cot), ma_dong) for ma_dong in bang.get_children("")]
    cac_muc.sort(key=lambda cap: _khoa_sap_xep(cap[0]), reverse=giam_dan)
    for vi_tri, (_, ma_dong) in enumerate(cac_muc):
        bang.move(ma_dong, "", vi_tri)
        bang.item(ma_dong, tags=("even" if vi_tri % 2 == 0 else "odd",))
    bang.heading(ma_cot, command=lambda c=ma_cot: sap_xep_bang(bang, c, not giam_dan))


def tao_bang(cha, danh_sach_cot, cac_dong, chieu_cao=12):
    """danh_sach_cot: (ma_cot, tieu_de, do_rong), cac_dong: list[dict]. Có hỗ trợ bấm tiêu đề để sắp xếp."""
    khung = ttk.Frame(cha)
    khung.pack(fill="both", expand=True, pady=(12, 0))
    ten_cot = [cot[0] for cot in danh_sach_cot]
    bang = ttk.Treeview(khung, columns=ten_cot, show="headings", height=chieu_cao, selectmode="browse")
    cuon_doc = ttk.Scrollbar(khung, orient="vertical", command=bang.yview)
    cuon_ngang = ttk.Scrollbar(khung, orient="horizontal", command=bang.xview)
    bang.configure(yscrollcommand=cuon_doc.set, xscrollcommand=cuon_ngang.set)
    bang.grid(row=0, column=0, sticky="nsew")
    cuon_doc.grid(row=0, column=1, sticky="ns")
    cuon_ngang.grid(row=1, column=0, sticky="ew")
    khung.grid_rowconfigure(0, weight=1)
    khung.grid_columnconfigure(0, weight=1)
    for ma_cot, tieu_de, do_rong in danh_sach_cot:
        bang.heading(ma_cot, text=tieu_de, command=lambda c=ma_cot: sap_xep_bang(bang, c, False))
        bang.column(ma_cot, width=do_rong, minwidth=65, stretch=False)
    bang.tag_configure("even", background="#f3f7f8")
    bang._ban_ghi = {}
    for i, dong in enumerate(cac_dong):
        gia_tri = [dong.get(k, "") for k in ten_cot]
        gia_tri = ["" if v is None else v for v in gia_tri]
        ma_dong = bang.insert("", "end", values=gia_tri, tags=("even" if i % 2 == 0 else "odd",))
        bang._ban_ghi[ma_dong] = dong
    return bang


class FormModal(tk.Toplevel):
    def __init__(self, cha, tieu_de, cac_truong, khi_xac_nhan, mac_dinh=None, lua_chon=None,
                 truong_mat=(), chi_doc=(), nhan_nut="Lưu / Xác nhận"):
        super().__init__(cha)
        self.title(tieu_de)
        self.transient(cha)
        self.grab_set()
        self.configure(bg=MAU_TRANG)
        self.resizable(True, True)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.gia_tri = {}
        mac_dinh, lua_chon = mac_dinh or {}, lua_chon or {}
        khung = tk.Frame(self, bg=MAU_TRANG, padx=24, pady=18)
        khung.pack(fill="both", expand=True)
        tao_nhan(khung, tieu_de, 17, in_dam=True).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 16))
        for i, (ma_truong, nhan) in enumerate(cac_truong, 1):
            tao_nhan(khung, nhan, 10).grid(row=i, column=0, sticky="w", pady=5, padx=(0, 16))
            bien = tk.StringVar(value=str(mac_dinh.get(ma_truong, "")))
            self.gia_tri[ma_truong] = bien
            if ma_truong in lua_chon:
                o_nhap = ttk.Combobox(khung, textvariable=bien, values=lua_chon[ma_truong], state="readonly", width=43)
                if not bien.get() and lua_chon[ma_truong]:
                    bien.set(lua_chon[ma_truong][0])
            else:
                o_nhap = ttk.Entry(khung, textvariable=bien, width=46, show="*" if ma_truong in truong_mat else "")
                if ma_truong in chi_doc:
                    o_nhap.configure(state="readonly")
            o_nhap.grid(row=i, column=1, sticky="ew", pady=5, ipady=4)
        khung.columnconfigure(1, weight=1)
        chan = tk.Frame(khung, bg=MAU_TRANG)
        chan.grid(row=len(cac_truong) + 1, column=0, columnspan=2, sticky="e", pady=(18, 0))

        def xac_nhan():
            try:
                khi_xac_nhan({k: v.get() if k in truong_mat else v.get().strip() for k, v in self.gia_tri.items()})
            except LoiHetPhien as exc:
                messagebox.showerror("Phiên làm việc", str(exc), parent=self)
                self.destroy()
                cha.event_generate("<<SessionExpired>>", when="tail")
                return
            except Exception as exc:
                messagebox.showerror("Không thể thực hiện", str(exc), parent=self)
                return
            self.destroy()

        ttk.Button(chan, text="Hủy", command=self.destroy).pack(side="left", padx=6)
        ttk.Button(chan, text=nhan_nut, style="Accent.TButton", command=xac_nhan).pack(side="left")
        self.bind("<Escape>", lambda _: self.destroy())
        self.update_idletasks()
        self.geometry(f"+{max(0, cha.winfo_rootx() + 75)}+{max(0, cha.winfo_rooty() + 45)}")


class KhungCoBan:
    def __init__(self, ung_dung):
        self.ung_dung = ung_dung


class StyleUtil:
    tao_nhan = staticmethod(tao_nhan)
    tao_bang = staticmethod(tao_bang)
    dong_dang_chon = staticmethod(dong_dang_chon)
    sap_xep_bang = staticmethod(sap_xep_bang)
