"""Màn hình nhập điểm và công bố điểm (UC06, UC07)."""
import tkinter as tk
from tkinter import messagebox

from .StyleUtil import FormModal, KhungCoBan, MAU_MO, MAU_NHAN_DAM, MAU_TRANG, dong_dang_chon, tao_bang, tao_nhan


class GradePanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        ds_lop = ud.bo_dieu_khien.lop_hoc_phan.tim_lop_hoc_phan(ud.phien)
        thanh_loc = ud.thanh_cong_cu()
        lop_chon = ud.bo_loc(thanh_loc, "Lớp học phần", "", [x["id"] for x in ds_lop])
        if ds_lop:
            lop_chon.set(next((x["id"] for x in ds_lop if x["published"] != "Đã công bố"), ds_lop[0]["id"]))
        khung_bang = tk.Frame(ud.the_noi_dung, bg=MAU_TRANG)

        def tai_du_lieu():
            ud.lop_diem = None
            for con in khung_bang.winfo_children():
                con.destroy()
            if not lop_chon.get():
                tao_nhan(khung_bang, "Chưa có lớp học phần.", 12, MAU_MO).pack(anchor="w")
                return
            ud.lop_diem, ud.thanh_phan_diem, cac_dong = ud.bo_dieu_khien.diem.lay_so_diem(ud.phien, lop_chon.get())
            trang_thai = (
                "Đã công bố"
                if ud.lop_diem.da_cong_bo
                else "Đã đề nghị công bố"
                if ud.lop_diem.da_de_nghi_cong_bo
                else "Nháp"
            )
            tao_nhan(
                khung_bang,
                f"Lớp {lop_chon.get()}   |   {trang_thai}   |   {len(cac_dong)} sinh viên",
                14,
                MAU_NHAN_DAM,
                in_dam=True,
            ).pack(anchor="w", pady=(12, 0))
            cot = (
                [("student", "Sinh viên", 265)]
                + [(tp.ma, f"{tp.ten} /{tp.diem_toi_da:g}", 125) for tp in ud.thanh_phan_diem]
                + [("total", "Tổng kết", 90), ("status", "Trạng thái", 125)]
            )
            du_lieu = [
                {
                    **r,
                    **r["scores"],
                    "total": r["result"].tong_diem if r["result"] else "",
                    "status": "Đã công bố" if r["published"] else "Nháp",
                }
                for r in cac_dong
            ]
            ud.bang_diem = tao_bang(khung_bang, cot, du_lieu)

        ud.nut(thanh_loc, "Tải bảng điểm", tai_du_lieu)
        if "grade.write" in ud.tap_quyen:
            def nhap_diem():
                if not getattr(ud, "lop_diem", None) or ud.lop_diem.ma != lop_chon.get():
                    raise ValueError("Hãy tải bảng điểm của lớp vừa chọn.")
                dong = dong_dang_chon(ud.bang_diem)
                cac_nhan = {f"{tp.ten} (tối đa {tp.diem_toi_da:g})": tp.ma for tp in ud.thanh_phan_diem}

                def luu(d):
                    ud.bo_dieu_khien.diem.nhap_diem(ud.phien, dong["id"], cac_nhan[d["component"]], d["score"])
                    tai_du_lieu()

                FormModal(
                    ud.cua_so,
                    "Lưu điểm nháp",
                    [("component", "Thành phần"), ("score", "Điểm")],
                    luu,
                    lua_chon={"component": list(cac_nhan)},
                )

            ud.nut(thanh_loc, "Nhập điểm", nhap_diem, True)
        if "grade.request" in ud.tap_quyen:
            def de_nghi():
                if not getattr(ud, "lop_diem", None) or ud.lop_diem.ma != lop_chon.get():
                    raise ValueError("Hãy tải bảng điểm của lớp vừa chọn.")
                if messagebox.askyesno(
                    "Đề nghị công bố",
                    f"Chốt điểm nháp lớp {lop_chon.get()} và gửi đề nghị công bố?",
                    parent=ud.cua_so,
                ):
                    ud.bo_dieu_khien.diem.de_nghi_cong_bo(ud.phien, lop_chon.get())
                    tai_du_lieu()

            ud.nut(thanh_loc, "Đề nghị công bố", de_nghi)
        if "grade.publish" in ud.tap_quyen:
            def cong_bo():
                if not getattr(ud, "lop_diem", None) or ud.lop_diem.ma != lop_chon.get():
                    raise ValueError("Hãy tải bảng điểm của lớp vừa chọn.")
                if messagebox.askyesno(
                    "Công bố điểm",
                    f"Công bố toàn bộ điểm lớp {lop_chon.get()}? Điểm sẽ được khóa.",
                    parent=ud.cua_so,
                ):
                    canh_bao = ud.bo_dieu_khien.diem.cong_bo_diem(ud.phien, lop_chon.get())
                    tai_du_lieu()
                    messagebox.showinfo(
                        "Đã công bố",
                        "Điểm đã công bố."
                        + (" Một số xử lý hậu kỳ cần kiểm tra: " + ", ".join(canh_bao) if canh_bao else ""),
                        parent=ud.cua_so,
                    )

            ud.nut(thanh_loc, "Công bố điểm", cong_bo, True)
        khung_bang.pack(fill="both", expand=True)
        tai_du_lieu()
