"""Màn hình thống kê và xuất báo cáo học vụ (UC09)."""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from src.view.StyleUtil import KhungCoBan, MAU_TRANG, tao_bang


class ReportPanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        tham_chieu = ud.bo_dieu_khien.danh_muc.lay_tham_chieu(ud.phien)
        thanh_loc = ud.thanh_cong_cu()
        hoc_ky = ud.bo_loc(thanh_loc, "Học kỳ", "", [""] + [r["id"] for r in tham_chieu["term"]])
        khoa = ud.bo_loc(thanh_loc, "Khoa", "", [""] + [r["id"] for r in tham_chieu["faculty"]])
        ma_lop = ud.bo_loc(thanh_loc, "Mã lớp")
        khung_bang = tk.Frame(ud.the_noi_dung, bg=MAU_TRANG)

        def lay_bo_loc():
            return {"term_id": hoc_ky.get(), "faculty_id": khoa.get(), "section_id": ma_lop.get()}

        def tai_du_lieu():
            for con in khung_bang.winfo_children():
                con.destroy()
            tieu_de, cac_dong = ud.bo_dieu_khien.bao_cao.lay_du_lieu(ud.phien, lay_bo_loc())
            cac_khoa = [str(i) for i in range(len(tieu_de))]
            tao_bang(
                khung_bang,
                [(k, h, w) for k, h, w in zip(cac_khoa, tieu_de, [85, 200, 125, 85, 80, 80, 80, 65])],
                [dict(zip(cac_khoa, d)) for d in cac_dong],
            )

        def xuat(dinh_dang):
            duong_dan = filedialog.asksaveasfilename(
                parent=ud.cua_so,
                defaultextension="." + dinh_dang,
                filetypes=[(dinh_dang.upper(), "*." + dinh_dang)],
                initialfile="bao_cao_hoc_vu." + dinh_dang,
            )
            if duong_dan:
                ket_qua = ud.bo_dieu_khien.bao_cao.yeu_cau_xuat(ud.phien, lay_bo_loc(), dinh_dang, Path(duong_dan))
                messagebox.showinfo("Đã xuất báo cáo", str(ket_qua), parent=ud.cua_so)

        thanh_tac_vu = ud.thanh_cong_cu()
        thanh_tac_vu.pack_configure(pady=(8, 0))
        ud.nut(thanh_tac_vu, "Thống kê", tai_du_lieu)
        ud.nut(thanh_tac_vu, "CSV", lambda: xuat("csv"))
        ud.nut(thanh_tac_vu, "PDF", lambda: xuat("pdf"), True)
        khung_bang.pack(fill="both", expand=True)
        tai_du_lieu()
