"""Dịch vụ hồ sơ sinh viên và thông báo học vụ (UC02)."""
from src.model import LoiNghiepVu, SinhVien, bat_buoc
from src.services.BaoMat import khoa_cua_sinh_vien
from src.services.DichVuCoBan import DichVuCoBan, ghi_nhat_ky, tao_ma


class DichVuSinhVien(DichVuCoBan):
    def xem_ho_so(self, phien, ma_sinh_vien) -> SinhVien:
        with self.csdl.mo_giao_dich() as gd:
            self.kiem_tra_quyen(
                gd,
                phien,
                "profile.read",
                ma_sinh_vien=ma_sinh_vien,
                ma_khoa=khoa_cua_sinh_vien(gd.kho, ma_sinh_vien),
            )
            return gd.kho.sinh_vien(ma_sinh_vien)

    def danh_sach_sinh_vien(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            self.quan_ly_phien.xac_thuc_phien(gd.kho, phien)
            cac_ma = [
                dong["id"]
                for dong in gd.kho.tat_ca("student")
                if self.co_quyen(
                    gd,
                    phien,
                    "profile.read",
                    ma_sinh_vien=dong["id"],
                    ma_khoa=khoa_cua_sinh_vien(gd.kho, dong["id"]),
                )
            ]
        return [self.xem_ho_so(phien, ma) for ma in cac_ma]

    def cap_nhat_ho_so(self, phien, ma_sinh_vien, thay_doi):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            self.kiem_tra_quyen(gd, phien, "profile.write", ma_khoa=khoa_cua_sinh_vien(gd.kho, ma_sinh_vien))
            sv = gd.kho.sinh_vien(ma_sinh_vien)
            du_lieu = dict(
                ma_sinh_vien=sv.ma_sinh_vien,
                ma_chuong_trinh=sv.ma_chuong_trinh,
                ma_khoa_hoc=sv.ma_khoa_hoc,
                trang_thai=sv.trang_thai.value,
                ho_ten=sv.ho_ten,
            )
            anh_xa_cot = {
                "student_code": "ma_sinh_vien",
                "program_id": "ma_chuong_trinh",
                "cohort_id": "ma_khoa_hoc",
                "status": "trang_thai",
                "full_name": "ho_ten",
            }
            chuan_hoa = {anh_xa_cot.get(k, k): v for k, v in thay_doi.items()}
            if set(chuan_hoa) - du_lieu.keys():
                raise LoiNghiepVu("Trường hồ sơ không được hỗ trợ.")
            du_lieu.update(chuan_hoa)
            sv_moi = SinhVien(ma_sinh_vien, bat_buoc(du_lieu.pop("ho_ten"), "Họ tên"), **du_lieu)
            trung = gd.kho.mot("student", student_code=sv_moi.ma_sinh_vien)
            if trung and trung["id"] != ma_sinh_vien:
                raise LoiNghiepVu("BR01: Mã sinh viên đã tồn tại.")
            chuong_trinh = gd.kho.yeu_cau("program", id=sv_moi.ma_chuong_trinh)
            khoa_moi = gd.kho.yeu_cau("department", id=chuong_trinh["department_id"])["faculty_id"]
            self.kiem_tra_quyen(gd, phien, "profile.write", ma_khoa=khoa_moi)
            gd.kho.yeu_cau("cohort", id=sv_moi.ma_khoa_hoc)
            gd.kho.cap_nhat("person", {"full_name": sv_moi.ho_ten}, id=ma_sinh_vien)
            gd.kho.cap_nhat(
                "student",
                dict(
                    student_code=sv_moi.ma_sinh_vien,
                    program_id=sv_moi.ma_chuong_trinh,
                    cohort_id=sv_moi.ma_khoa_hoc,
                    status=sv_moi.trang_thai.value,
                ),
                id=ma_sinh_vien,
            )
            ghi_nhat_ky(gd.kho, phien, "UPDATE_PROFILE", "student", ma_sinh_vien)
            return gd.kho.sinh_vien(ma_sinh_vien)

    def them_sinh_vien(self, phien, du_lieu):
        anh_xa = {
            "student_code": "ma_sinh_vien",
            "full_name": "ho_ten",
            "program_id": "ma_chuong_trinh",
            "cohort_id": "ma_khoa_hoc",
            "status": "trang_thai",
        }
        tham_so = {anh_xa.get(k, k): v for k, v in du_lieu.items()}
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            sv = SinhVien(tao_ma(), **tham_so)
            chuong_trinh = gd.kho.yeu_cau("program", id=sv.ma_chuong_trinh)
            khoa = gd.kho.yeu_cau("department", id=chuong_trinh["department_id"])["faculty_id"]
            self.kiem_tra_quyen(gd, phien, "profile.write", ma_khoa=khoa)
            gd.kho.yeu_cau("cohort", id=sv.ma_khoa_hoc)
            if gd.kho.mot("student", student_code=sv.ma_sinh_vien):
                raise LoiNghiepVu("BR01: Mã sinh viên đã tồn tại.")
            gd.kho.them("person", dict(id=sv.ma, full_name=sv.ho_ten))
            gd.kho.them(
                "student",
                dict(
                    id=sv.ma,
                    student_code=sv.ma_sinh_vien,
                    program_id=sv.ma_chuong_trinh,
                    cohort_id=sv.ma_khoa_hoc,
                    status=sv.trang_thai.value,
                ),
            )
            ghi_nhat_ky(gd.kho, phien, "CREATE_PROFILE", "student", sv.ma)
            return gd.kho.sinh_vien(sv.ma)

    def danh_sach_thong_bao(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            self.quan_ly_phien.xac_thuc_phien(gd.kho, phien)
            self.kiem_tra_quyen(gd, phien, "notification.read", ma_sinh_vien=phien.ma_nguoi)
            return sorted(
                gd.kho.tat_ca("notification", student_id=phien.ma_nguoi),
                key=lambda x: x["created_at"],
                reverse=True,
            )
