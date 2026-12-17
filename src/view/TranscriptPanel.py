"""Màn hình xem bảng điểm và GPA (UC05)."""
import tkinter as tk

from .StyleUtil import KhungCoBan, MAU_MO, MAU_NHAN_DAM, MAU_TRANG, tao_bang, tao_nhan


class TranscriptPanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        thanh_loc = ud.thanh_cong_cu()
        if "self" in ud.tap_quyen.get("transcript.read", ()):
            ma_sv = tk.StringVar(value=ud.phien.ma_nguoi)
        else:
            ds_sv = ud.bo_dieu_khien.sinh_vien.danh_sach_sinh_vien(ud.phien)
            ma_sv = ud.bo_loc(thanh_loc, "Sinh viên", "", [x["id"] for x in ds_sv])
            if ds_sv:
                ma_sv.set(ds_sv[0]["id"])
        tham_chieu = ud.bo_dieu_khien.danh_muc.lay_tham_chieu(ud.phien)
        hoc_ky = ud.bo_loc(thanh_loc, "Học kỳ", "", [""] + [x["id"] for x in tham_chieu["term"]])
        khung_bang = tk.Frame(ud.the_noi_dung, bg=MAU_TRANG)

        def tai_du_lieu():
            for con in khung_bang.winfo_children():
                con.destroy()
            if not ma_sv.get():
                tao_nhan(khung_bang, "Chưa có hồ sơ được truy cập.", 12, MAU_MO).pack(anchor="w")
                return
            bd = ud.bo_dieu_khien.bang_diem.xem_bang_diem(ud.phien, ma_sv.get(), hoc_ky.get())
            gpa = bd.tinh_gpa()
            chi_so = f"GPA: {gpa:.2f}" if gpa is not None else "GPA: Chưa xác định"
            tao_nhan(
                khung_bang,
                f"{chi_so}   |   Tín chỉ tích lũy theo phạm vi: {bd.tin_chi_tich_luy()}",
                16,
                MAU_NHAN_DAM,
                in_dam=True,
            ).pack(anchor="w", pady=14)
            cac_dong = [
                dict(
                    course=d.ma_hoc_phan,
                    name=d.ten_hoc_phan,
                    section=d.ma_lop,
                    term=d.ma_hoc_ky,
                    credits=d.so_tin_chi,
                    total=f"{d.ket_qua.tong_diem:.2f}",
                    gpa=d.ket_qua.diem_he_4,
                    status="Đạt" if d.ket_qua.dat else "Không đạt",
                )
                for d in bd.cac_dong
            ]
            tao_bang(
                khung_bang,
                [
                    ("course", "Mã HP", 90),
                    ("name", "Học phần", 240),
                    ("term", "Học kỳ", 125),
                    ("section", "Lớp", 75),
                    ("credits", "TC", 60),
                    ("total", "Điểm /10", 90),
                    ("gpa", "Điểm /4", 85),
                    ("status", "Kết quả", 110),
                ],
                cac_dong,
            )

        ud.nut(thanh_loc, "Xem bảng điểm", tai_du_lieu, True)
        khung_bang.pack(fill="both", expand=True)
        tai_du_lieu()
