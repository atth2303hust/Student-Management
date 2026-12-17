"""Dịch vụ quản lý tài khoản, vai trò, phạm vi và nhật ký hệ thống (UC10)."""
from src.model import LoiNghiepVu, bat_buoc
from src.services.DichVuCoBan import DichVuCoBan, ghi_nhat_ky, tao_ma
from src.services.BaoMat import bam_mat_khau, khoa_cua_hoc_phan


class DichVuPhanQuyen(DichVuCoBan):
    def kiem_tra_quyen(self, giao_dich, phien, hanh_dong, **doi_tuong):
        self.quan_ly_phien.kiem_tra_quyen(giao_dich.kho, phien, hanh_dong, **doi_tuong)

    def _pham_vi_quan_tri(self, kho, phien):
        pham_vi = self.quan_ly_phien.lay_quyen(kho, phien).get("account.manage", set())
        if not pham_vi:
            raise LoiNghiepVu("BR12: Bạn không có quyền quản trị tài khoản.")
        return pham_vi

    def _pham_vi_duoc_quan_ly(self, kho, pham_vi_quan_tri, pham_vi):
        if "all" in pham_vi_quan_tri or pham_vi in pham_vi_quan_tri:
            return True
        if pham_vi.startswith("section:"):
            lop = kho.mot("section", id=pham_vi.split(":", 1)[1])
            return bool(lop and f"faculty:{khoa_cua_hoc_phan(kho, lop['course_id'])}" in pham_vi_quan_tri)
        return False

    def _kiem_tra_gan_quyen(self, gd, phien, ma_vai_tro, pham_vi):
        pham_vi_co = self._pham_vi_quan_tri(gd.kho, phien)
        if "all" not in pham_vi_co and (ma_vai_tro == "ADMIN" or not self._pham_vi_duoc_quan_ly(gd.kho, pham_vi_co, pham_vi)):
            raise LoiNghiepVu("BR12: Vai trò hoặc phạm vi vượt quyền quản trị được cấp.")

    def pham_vi_vai_tro(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            pham_vi_co = self._pham_vi_quan_tri(gd.kho, phien)
            lua_chon = ["all", "self", "assigned"]
            lua_chon += [f"faculty:{dong['id']}" for dong in gd.kho.tat_ca("faculty")]
            lua_chon += [f"section:{dong['id']}" for dong in gd.kho.tat_ca("section")]
            return [pv for pv in lua_chon if self._pham_vi_duoc_quan_ly(gd.kho, pham_vi_co, pv)]

    def danh_sach_tai_khoan(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            kho = gd.kho
            pham_vi_co = self._pham_vi_quan_tri(kho, phien)
            ket_qua = []
            for tk in kho.tat_ca("account"):
                phan_quyen = kho.tat_ca("account_role", account_id=tk["id"])
                if "all" not in pham_vi_co:
                    phan_quyen = [dong for dong in phan_quyen if self._pham_vi_duoc_quan_ly(kho, pham_vi_co, dong["scope"])]
                    gv_hop_le = any(
                        self._pham_vi_duoc_quan_ly(kho, pham_vi_co, f"section:{lop['id']}")
                        for lop in kho.tat_ca("section", lecturer_id=tk["person_id"])
                    )
                    if not phan_quyen and not gv_hop_le:
                        continue
                ket_qua.append(
                    {k: tk[k] for k in ("id", "person_id", "username", "is_locked")}
                    | {
                        "full_name": kho.yeu_cau("person", id=tk["person_id"])["full_name"],
                        "roles": ", ".join(f'{dong["role_id"]}@{dong["scope"]}' for dong in phan_quyen),
                    }
                )
            return ket_qua

    def danh_sach_nhan_su(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            self.kiem_tra_quyen(gd, phien, "account.manage")
            return gd.kho.tat_ca("person")

    def danh_sach_nhat_ky(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            pham_vi_co = self.quan_ly_phien.lay_quyen(gd.kho, phien).get("audit.read", set())
            if not pham_vi_co:
                raise LoiNghiepVu("BR12: Bạn không có quyền xem nhật ký.")
            cac_dong = gd.kho.tat_ca("audit_log")
            if "all" not in pham_vi_co:
                cac_dong = [
                    dong
                    for dong in cac_dong
                    if dong["action"] in ("ASSIGN_ROLE", "REVOKE_ROLE")
                    and "@" in dong["detail"]
                    and self._pham_vi_duoc_quan_ly(gd.kho, pham_vi_co, dong["detail"].split("@", 1)[1])
                ]
            return sorted(cac_dong, key=lambda dong: dong["occurred_at"], reverse=True)

    def _kiem_tra_pham_vi_hop_le(self, kho, ma_tai_khoan, ma_vai_tro, pham_vi):
        tai_khoan = kho.yeu_cau("account", id=ma_tai_khoan)
        kho.yeu_cau("role", id=ma_vai_tro)
        if ma_vai_tro == "STUDENT":
            kho.yeu_cau("student", id=tai_khoan["person_id"])
            if pham_vi == "self":
                return
        elif ma_vai_tro == "LECTURER":
            kho.yeu_cau("lecturer", id=tai_khoan["person_id"])
            if pham_vi == "assigned":
                return
            if pham_vi.startswith("section:"):
                lop = kho.yeu_cau("section", id=pham_vi.split(":", 1)[1])
                if lop["lecturer_id"] == tai_khoan["person_id"]:
                    return
                raise LoiNghiepVu("BR12: Giảng viên không phụ trách lớp này.")
        elif ma_vai_tro in ("REGISTRAR", "ADMIN"):
            if pham_vi == "all":
                return
            if pham_vi.startswith("faculty:"):
                kho.yeu_cau("faculty", id=pham_vi.split(":", 1)[1])
                return
            if pham_vi.startswith("section:"):
                kho.yeu_cau("section", id=pham_vi.split(":", 1)[1])
                return
        raise LoiNghiepVu("BR12: Phạm vi không hợp lệ cho vai trò.")

    def gan_vai_tro(self, phien, ma_tai_khoan, ma_vai_tro, pham_vi):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            self._kiem_tra_gan_quyen(gd, phien, ma_vai_tro, pham_vi)
            self._kiem_tra_pham_vi_hop_le(gd.kho, ma_tai_khoan, ma_vai_tro, pham_vi)
            khoa = dict(account_id=ma_tai_khoan, role_id=ma_vai_tro, scope=pham_vi)
            if gd.kho.mot("account_role", **khoa):
                raise LoiNghiepVu("Vai trò và phạm vi này đã được gán.")
            gd.kho.them("account_role", khoa)
            ghi_nhat_ky(gd.kho, phien, "ASSIGN_ROLE", "account", ma_tai_khoan, f"{ma_vai_tro}@{pham_vi}")

    def _dam_bao_con_admin(self, kho):
        ds_admin = kho.tat_ca("account_role", role_id="ADMIN", scope="all")
        if not any(not kho.yeu_cau("account", id=a["account_id"])["is_locked"] for a in ds_admin):
            raise LoiNghiepVu("Cần duy trì ít nhất một tài khoản quản trị viên hoạt động.")

    def thu_hoi_vai_tro(self, phien, ma_tai_khoan, ma_vai_tro, pham_vi):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            self._kiem_tra_gan_quyen(gd, phien, ma_vai_tro, pham_vi)
            if not gd.kho.xoa("account_role", account_id=ma_tai_khoan, role_id=ma_vai_tro, scope=pham_vi):
                raise LoiNghiepVu("Không có lần gán vai trò này.")
            self._dam_bao_con_admin(gd.kho)
            ghi_nhat_ky(gd.kho, phien, "REVOKE_ROLE", "account", ma_tai_khoan, f"{ma_vai_tro}@{pham_vi}")

    def khoa_mo_tai_khoan(self, phien, ma_tai_khoan, khoa_lai):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            self.kiem_tra_quyen(gd, phien, "account.manage")
            gd.kho.yeu_cau("account", id=ma_tai_khoan)
            gd.kho.cap_nhat("account", {"is_locked": int(khoa_lai)}, id=ma_tai_khoan)
            self._dam_bao_con_admin(gd.kho)
            ghi_nhat_ky(gd.kho, phien, "LOCK_ACCOUNT" if khoa_lai else "UNLOCK_ACCOUNT", "account", ma_tai_khoan)

    def tao_tai_khoan(self, phien, ma_nguoi, ten_dang_nhap, mat_khau):
        ten_dang_nhap = bat_buoc(ten_dang_nhap, "Tên đăng nhập").lower()
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            self.kiem_tra_quyen(gd, phien, "account.manage")
            gd.kho.yeu_cau("person", id=ma_nguoi)
            if gd.kho.mot("account", username=ten_dang_nhap):
                raise LoiNghiepVu("Tên đăng nhập đã tồn tại.")
            ma = tao_ma()
            gd.kho.them(
                "account",
                dict(id=ma, person_id=ma_nguoi, username=ten_dang_nhap, password_hash=bam_mat_khau(mat_khau), is_locked=0),
            )
            ghi_nhat_ky(gd.kho, phien, "CREATE_ACCOUNT", "account", ma)
            return ma
