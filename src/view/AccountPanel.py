"""Màn hình quản trị tài khoản, phân quyền và nhật ký thao tác (UC10)."""
from tkinter import messagebox

from src.services.BaoMat import TEN_VAI_TRO
from .StyleUtil import FormModal, KhungCoBan, MAU_MO, dong_dang_chon, tao_bang, tao_nhan


class AccountPanel(KhungCoBan):
    def hien_thi(self):
        ud = self.ung_dung
        cac_dong = ud.bo_dieu_khien.tai_khoan.danh_sach_tai_khoan(ud.phien)
        thanh_cong_cu = ud.thanh_cong_cu()
        bang = tao_bang(
            ud.the_noi_dung,
            [
                ("username", "Tài khoản", 125),
                ("full_name", "Họ tên", 210),
                ("roles", "Vai trò @ phạm vi", 320),
                ("state", "Trạng thái", 115),
            ],
            [{**r, "state": "Đã khóa" if r["is_locked"] else "Hoạt động"} for r in cac_dong],
        )

        def quan_ly_vai_tro(gan_moi):
            dong = dong_dang_chon(bang)
            ds_pham_vi = ud.bo_dieu_khien.tai_khoan.pham_vi_vai_tro(ud.phien)
            FormModal(
                ud.cua_so,
                "Gán vai trò" if gan_moi else "Thu hồi vai trò",
                [("role_id", "Vai trò"), ("scope", "Phạm vi")],
                lambda d: (
                    ud.bo_dieu_khien.tai_khoan.cap_nhat_vai_tro(ud.phien, dong["id"], d["role_id"], d["scope"], gan_moi),
                    ud.lam_moi(),
                ),
                lua_chon={"role_id": list(TEN_VAI_TRO), "scope": ds_pham_vi},
            )

        def khoa_mo():
            dong = dong_dang_chon(bang)
            if messagebox.askyesno("Xác nhận", "Đổi trạng thái khóa của tài khoản?", parent=ud.cua_so):
                ud.bo_dieu_khien.tai_khoan.khoa_mo_tai_khoan(ud.phien, dong["id"], not dong["is_locked"])
                ud.lam_moi()

        def tao_moi():
            ds_nguoi = ud.bo_dieu_khien.tai_khoan.danh_sach_nhan_su(ud.phien)
            lua_chon = {f"{r['full_name']} ({r['id']})": r["id"] for r in ds_nguoi}
            FormModal(
                ud.cua_so,
                "Tạo tài khoản",
                [("person", "Hồ sơ"), ("username", "Tên đăng nhập"), ("password", "Mật khẩu")],
                lambda d: (
                    ud.bo_dieu_khien.tai_khoan.tao_tai_khoan(ud.phien, lua_chon[d["person"]], d["username"], d["password"]),
                    ud.lam_moi(),
                ),
                lua_chon={"person": list(lua_chon)},
                truong_mat=("password",),
            )

        if "all" in ud.tap_quyen.get("account.manage", ()):
            ud.nut(thanh_cong_cu, "Tạo tài khoản", tao_moi, True)
            ud.nut(thanh_cong_cu, "Khóa / Mở khóa", khoa_mo)
        ud.nut(thanh_cong_cu, "Gán vai trò", lambda: quan_ly_vai_tro(True))
        ud.nut(thanh_cong_cu, "Thu hồi", lambda: quan_ly_vai_tro(False))

    def nhat_ky(self):
        ud = self.ung_dung
        tat_ca_dong = ud.bo_dieu_khien.tai_khoan.danh_sach_nhat_ky(ud.phien)
        thanh = ud.thanh_cong_cu()
        cac_hanh_dong = sorted({d["action"] for d in tat_ca_dong})
        loc_hd = ud.bo_loc(thanh, "Hành động", "", [""] + cac_hanh_dong)
        loc_tu_khoa = ud.bo_loc(thanh, "Từ khóa")

        import tkinter as tk
        from .StyleUtil import MAU_TRANG
        khung_bang = tk.Frame(ud.the_noi_dung, bg=MAU_TRANG)
        khung_bang.pack(fill="both", expand=True)

        def tai():
            for con in khung_bang.winfo_children():
                con.destroy()
            hd = loc_hd.get().strip()
            kw = loc_tu_khoa.get().strip().casefold()
            cac_dong = [
                d for d in tat_ca_dong
                if (not hd or d["action"] == hd)
                and (not kw or kw in f"{d['actor_id']} {d['action']} {d['target_type']} {d['target_id']} {d['detail']}".casefold())
            ]
            tao_nhan(khung_bang, f"Hiển thị {len(cac_dong)} / {len(tat_ca_dong)} bản ghi nhật ký (bấm tiêu đề cột để sắp xếp)", 11, MAU_MO).pack(
                anchor="w", pady=(6, 0)
            )
            tao_bang(
                khung_bang,
                [
                    ("occurred_at", "Thời điểm", 200),
                    ("actor_id", "Tài khoản", 110),
                    ("action", "Hành động", 160),
                    ("target_type", "Đối tượng", 125),
                    ("target_id", "Mã", 160),
                    ("detail", "Chi tiết", 230),
                ],
                cac_dong,
            )

        ud.nut(thanh, "Lọc nhật ký", tai, True)
        tai()
