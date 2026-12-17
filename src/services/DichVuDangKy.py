"""Dịch vụ đăng ký và rút lớp học phần (UC04a, UC04b)."""
from src.model import DangKyHocPhan, LoiNghiepVu, TrangThaiDangKy, TrangThaiSinhVien
from src.services.DichVuBangDiem import lay_bang_diem
from src.services.DichVuCoBan import DichVuCoBan, ghi_nhat_ky, hien_tai, tao_ma


class DichVuDangKy(DichVuCoBan):
    def dang_ky_lop(self, phien, ma_lop):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            kho = gd.kho
            self.quan_ly_phien.xac_thuc_phien(kho, phien)
            ma_sv = phien.ma_nguoi
            self.kiem_tra_quyen(gd, phien, "enrollment.write", ma_sinh_vien=ma_sv)
            sv = kho.sinh_vien(ma_sv)
            lop = kho.lop_hoc_phan(ma_lop)
            hk = kho.hoc_ky(lop.ma_hoc_ky)
            hp = kho.hoc_phan(lop.ma_hoc_phan)
            if not hk.dang_mo_dang_ky(hien_tai()):
                raise LoiNghiepVu("BR02: Đã ngoài thời hạn đăng ký.")
            if sv.trang_thai != TrangThaiSinhVien.DANG_HOC:
                raise LoiNghiepVu("BR08: Sinh viên bị khóa hoặc đình chỉ.")
            if lop.da_cong_bo or lop.da_de_nghi_cong_bo:
                raise LoiNghiepVu("Lớp đã chốt danh sách để công bố điểm.")
            da_dat = {dong.ma_hoc_phan for dong in lay_bang_diem(gd, ma_sv).cac_dong if dong.ket_qua.dat}
            con_thieu = set(hp.lay_ds_tien_quyet()) - da_dat
            if con_thieu:
                raise LoiNghiepVu("BR03: Chưa đạt học phần tiên quyết: " + ", ".join(sorted(con_thieu)))
            if kho.mot("enrollment", student_id=ma_sv, section_id=lop.ma, status="ACTIVE"):
                raise LoiNghiepVu("BR05: Bạn đã đăng ký lớp này.")
            if not lop.con_cho(gd.dang_ky.dem_dang_hoc(lop.ma)):
                raise LoiNghiepVu("BR04: Lớp đã hết chỗ.")
            tong_tin_chi = hp.so_tin_chi
            for dong in kho.tat_ca("enrollment", student_id=ma_sv, status="ACTIVE"):
                lop_khac = kho.lop_hoc_phan(dong["section_id"])
                if lop_khac.ma_hoc_ky != lop.ma_hoc_ky:
                    continue
                if any(ca_a.trung_lich(ca_b) for ca_a in lop.lich_hoc for ca_b in lop_khac.lich_hoc):
                    raise LoiNghiepVu("BR06: Trùng lịch với lớp " + lop_khac.ma)
                tong_tin_chi += kho.hoc_phan(lop_khac.ma_hoc_phan).so_tin_chi
            if tong_tin_chi > hk.tin_chi_toi_da:
                raise LoiNghiepVu(f"BR07: Tổng tín chỉ {tong_tin_chi} vượt giới hạn {hk.tin_chi_toi_da}.")
            dang_ky = DangKyHocPhan(tao_ma(), ma_sv, ma_lop, TrangThaiDangKy.DANG_HOC, hien_tai())
            gd.dang_ky.luu(dang_ky)
            ghi_nhat_ky(kho, phien, "ENROLL", "enrollment", dang_ky.ma)
            return dang_ky

    def rut_lop(self, phien, ma_dang_ky):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            dk = gd.kho.dang_ky_hoc_phan(ma_dang_ky)
            self.kiem_tra_quyen(gd, phien, "enrollment.write", ma_sinh_vien=dk.ma_sinh_vien)
            lop = gd.kho.lop_hoc_phan(dk.ma_lop)
            if not gd.kho.hoc_ky(lop.ma_hoc_ky).co_the_rut(hien_tai()):
                raise LoiNghiepVu("BR02: Đã ngoài thời hạn rút lớp.")
            if lop.da_cong_bo or lop.da_de_nghi_cong_bo or gd.diem.lay(dk.ma).da_cong_bo:
                raise LoiNghiepVu("Lớp đã chốt danh sách để công bố điểm.")
            dk.rut_lop()
            gd.dang_ky.luu(dk)
            ghi_nhat_ky(gd.kho, phien, "WITHDRAW", "enrollment", dk.ma)

    def danh_sach_dang_ky(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            self.quan_ly_phien.xac_thuc_phien(gd.kho, phien)
            self.kiem_tra_quyen(gd, phien, "enrollment.write", ma_sinh_vien=phien.ma_nguoi)
            ket_qua = []
            for dong in gd.kho.tat_ca("enrollment", student_id=phien.ma_nguoi):
                lop = gd.kho.lop_hoc_phan(dong["section_id"])
                hp = gd.kho.hoc_phan(lop.ma_hoc_phan)
                ket_qua.append(
                    {
                        **dong,
                        "course": hp.ten,
                        "term": lop.ma_hoc_ky,
                        "credits": hp.so_tin_chi,
                        "schedule": "; ".join(x.mo_ta() for x in lop.lich_hoc),
                    }
                )
            return ket_qua
