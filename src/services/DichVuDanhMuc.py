"""Dịch vụ danh mục đào tạo, tra cứu lớp học phần và mở lớp (UC03, UC08)."""
from math import isclose

from src.model import (
    BoMon,
    ChuongTrinh,
    GiangVien,
    HocKy,
    HocPhan,
    Khoa,
    KhoaHoc,
    LoiNghiepVu,
    LopHocPhan,
    MonChuongTrinh,
    bat_buoc,
)
from src.model import ThanhPhanDiem
from src.services.BaoMat import khoa_cua_hoc_phan
from src.services.DichVuCoBan import DichVuCoBan, ghi_nhat_ky, tao_ma


class DichVuDanhMuc(DichVuCoBan):
    def lay_du_lieu_tham_chieu(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            quyen = self.quan_ly_phien.lay_quyen(gd.kho, phien)
            if not quyen.keys() & {"catalog.read", "catalog.write", "profile.write", "report.export", "account.manage"}:
                raise LoiNghiepVu("Bạn không được truy cập danh mục.")
            kho = gd.kho
            ds_khoa = [Khoa(ma=d["id"], ten=d["name"]) for d in kho.tat_ca("faculty")]
            ds_bo_mon = [BoMon(ma=d["id"], ten=d["name"], ma_khoa=d["faculty_id"]) for d in kho.tat_ca("department")]
            ds_ct = [ChuongTrinh(ma=d["id"], ten=d["name"], ma_bo_mon=d["department_id"]) for d in kho.tat_ca("program")]
            ds_khoa_hoc = [KhoaHoc(ma=d["id"], nam_nhap_hoc=d["entry_year"], ten=d["name"]) for d in kho.tat_ca("cohort")]
            ds_mon_ct = [MonChuongTrinh(d["program_id"], d["course_id"], d["is_required"]) for d in kho.tat_ca("curriculum_course")]
            return {
                "faculty": [dict(id=x.ma, name=x.lay_ten()) for x in ds_khoa],
                "department": [dict(id=x.ma, name=x.lay_ten(), faculty_id=x.ma_khoa) for x in ds_bo_mon],
                "program": [dict(id=x.ma, name=x.lay_ten(), department_id=x.ma_bo_mon) for x in ds_ct],
                "cohort": [dict(id=x.ma, name=x.lay_ten(), entry_year=x.nam_nhap_hoc) for x in ds_khoa_hoc],
                "curriculum_course": [dict(program_id=x.ma_chuong_trinh, course_id=x.ma_hoc_phan, is_required=x.la_bat_buoc()) for x in ds_mon_ct],
                **{bang: kho.tat_ca(bang) for bang in ("course", "term", "course_prerequisite")},
            }

    def danh_sach_giang_vien(self, phien):
        with self.csdl.mo_giao_dich() as gd:
            self.quan_ly_phien.xac_thuc_phien(gd.kho, phien)
            if "catalog.write" not in self.quan_ly_phien.lay_quyen(gd.kho, phien):
                raise LoiNghiepVu("Bạn không có quyền mở lớp.")
            return [gd.kho.giang_vien(r["id"]) for r in gd.kho.tat_ca("lecturer")]

    def them_giang_vien(self, phien, ma_giang_vien, ho_ten, ma_bo_mon):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            bo_mon = gd.kho.yeu_cau("department", id=ma_bo_mon)
            self.kiem_tra_quyen(gd, phien, "catalog.write", ma_khoa=bo_mon["faculty_id"])
            ma_gv = bat_buoc(ma_giang_vien, "Mã giảng viên")
            if gd.kho.mot("lecturer", lecturer_code=ma_gv):
                raise LoiNghiepVu("Mã giảng viên đã tồn tại.")
            gv = GiangVien(tao_ma(), bat_buoc(ho_ten, "Họ tên"), ma_gv, ma_bo_mon)
            gd.kho.them("person", dict(id=gv.ma, full_name=gv.ho_ten))
            gd.kho.them("lecturer", dict(id=gv.ma, lecturer_code=gv.ma_giang_vien, department_id=gv.ma_bo_mon))
            ghi_nhat_ky(gd.kho, phien, "CREATE_LECTURER", "lecturer", gv.ma)
            return gv

    def tim_lop_hoc_phan(self, phien, ma_hoc_ky="", bo_loc=None) -> list[LopHocPhan]:
        bo_loc = bo_loc or {}
        with self.csdl.mo_giao_dich() as gd:
            quyen = self.quan_ly_phien.lay_quyen(gd.kho, phien)
            if not quyen.keys() & {"catalog.read", "grade.read", "report.export", "catalog.write"}:
                raise LoiNghiepVu("Bạn không có quyền tra cứu lớp.")
            ket_qua = []
            for dong in gd.kho.tat_ca("section", **({"term_id": ma_hoc_ky} if ma_hoc_ky else {})):
                lop = gd.kho.lop_hoc_phan(dong["id"])
                hp = gd.kho.hoc_phan(lop.ma_hoc_phan)
                khoa = khoa_cua_hoc_phan(gd.kho, hp.ma)
                muc_tieu = dict(ma_sinh_vien=phien.ma_nguoi, ma_giang_vien=lop.ma_giang_vien, ma_khoa=khoa, ma_lop=lop.ma)
                if not self.co_quyen(gd, phien, "catalog.read", **muc_tieu):
                    continue
                if bo_loc.get("assigned") and lop.ma_giang_vien != phien.ma_nguoi:
                    continue
                tu_khoa = bo_loc.get("search", "").casefold()
                if tu_khoa and tu_khoa not in f"{lop.ma} {hp.ma} {hp.ten}".casefold():
                    continue
                if bo_loc.get("section_id") and lop.ma != bo_loc["section_id"]:
                    continue
                ket_qua.append(
                    LopHocPhan(
                        ma=lop.ma,
                        ma_giang_vien=lop.ma_giang_vien,
                        ma_hoc_phan=lop.ma_hoc_phan,
                        ma_hoc_ky=lop.ma_hoc_ky,
                        suc_chua=lop.suc_chua,
                        lich_hoc=lop.lich_hoc,
                        da_cong_bo=lop.da_cong_bo,
                        da_de_nghi_cong_bo=lop.da_de_nghi_cong_bo,
                        ten_hoc_phan=hp.ten,
                        so_tin_chi=hp.so_tin_chi,
                        ten_giang_vien=gd.kho.giang_vien(lop.ma_giang_vien).ten_hien_thi(),
                        cho_con_lai=lop.suc_chua - gd.dang_ky.dem_dang_hoc(lop.ma),
                        ma_khoa=khoa,
                    )
                )
            return ket_qua

    def cap_nhat_danh_muc(self, phien, bang, thay_doi, *, tao_moi=None):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            kho = gd.kho
            ho_tro = {"faculty", "department", "program", "cohort", "course", "term"}
            if bang not in ho_tro:
                raise LoiNghiepVu("Danh mục không được hỗ trợ.")
            if "catalog.write" not in self.quan_ly_phien.lay_quyen(kho, phien):
                raise LoiNghiepVu("BR12: Bạn không có quyền quản lý danh mục.")
            du_lieu = dict(thay_doi)
            ma = bat_buoc(du_lieu.pop("id", ""), "Mã danh mục")
            ban_cu = kho.mot(bang, id=ma)
            if tao_moi is True and ban_cu:
                raise LoiNghiepVu("Mã danh mục đã tồn tại.")
            if tao_moi is False and not ban_cu:
                raise LoiNghiepVu("Không tìm thấy danh mục cần cập nhật.")
            if bang == "course":
                tien_quyet = tuple(du_lieu.pop("prerequisite_ids", ()))
                hp = HocPhan(
                    ma=ma,
                    ten=du_lieu["name"],
                    so_tin_chi=du_lieu["credits"],
                    ma_bo_mon=du_lieu["department_id"],
                    chinh_sach=du_lieu.get("policy", "REGULAR"),
                    ds_tien_quyet=tien_quyet,
                )
                khoa = kho.yeu_cau("department", id=hp.ma_bo_mon)["faculty_id"]
                self.kiem_tra_quyen(gd, phien, "catalog.write", ma_khoa=khoa)
                if ban_cu:
                    self.kiem_tra_quyen(gd, phien, "catalog.write", ma_khoa=khoa_cua_hoc_phan(kho, ma))
                    if kho.mot("section", course_id=ma) and any(ban_cu[k] != du_lieu[k] for k in ("credits", "policy", "department_id")):
                        raise LoiNghiepVu("Học phần đã mở lớp: không đổi tín chỉ, chính sách hoặc bộ môn.")
                for mon_tq in tien_quyet:
                    kho.yeu_cau("course", id=mon_tq)
                    hang_doi, da_xem = [mon_tq], set()
                    while hang_doi:
                        hien_tai = hang_doi.pop()
                        if hien_tai == ma:
                            raise LoiNghiepVu("Quan hệ tiên quyết tạo chu trình.")
                        if hien_tai not in da_xem:
                            da_xem.add(hien_tai)
                            hang_doi.extend(x["prerequisite_id"] for x in kho.tat_ca("course_prerequisite", course_id=hien_tai))
                kho.luu(bang, {"id": ma}, du_lieu)
                kho.xoa("course_prerequisite", course_id=ma)
                for mon_tq in set(tien_quyet):
                    kho.them("course_prerequisite", dict(course_id=ma, prerequisite_id=mon_tq))
            elif bang == "term":
                self.kiem_tra_quyen(gd, phien, "catalog.write")
                hk = HocKy(
                    ma=ma,
                    ten=du_lieu["name"],
                    mo_dang_ky=du_lieu["enroll_from"],
                    dong_dang_ky=du_lieu["enroll_to"],
                    han_rut=du_lieu["withdraw_until"],
                    tin_chi_toi_da=du_lieu["max_credits"],
                )
                bat_buoc(hk.ten, "Tên kỳ")
                kho.luu(
                    bang,
                    {"id": ma},
                    {
                        **du_lieu,
                        **{k: du_lieu[k].isoformat() for k in ("enroll_from", "enroll_to", "withdraw_until")},
                    },
                )
            elif bang in ("faculty", "department", "program", "cohort"):
                self.kiem_tra_quyen(gd, phien, "catalog.write")
                truong_mong_doi = {
                    "faculty": {"name"},
                    "department": {"name", "faculty_id"},
                    "program": {"name", "department_id"},
                    "cohort": {"name", "entry_year"},
                }[bang]
                if set(du_lieu) != truong_mong_doi:
                    raise LoiNghiepVu("Trường danh mục không hợp lệ.")
                if bang == "faculty":
                    mo_hinh = Khoa(ma=ma, ten=du_lieu["name"])
                elif bang == "department":
                    mo_hinh = BoMon(ma=ma, ten=du_lieu["name"], ma_khoa=du_lieu["faculty_id"])
                    kho.yeu_cau("faculty", id=du_lieu["faculty_id"])
                elif bang == "program":
                    mo_hinh = ChuongTrinh(ma=ma, ten=du_lieu["name"], ma_bo_mon=du_lieu["department_id"])
                    kho.yeu_cau("department", id=du_lieu["department_id"])
                else:
                    mo_hinh = KhoaHoc(ma=ma, nam_nhap_hoc=du_lieu["entry_year"], ten=du_lieu["name"])
                    if not 1900 <= du_lieu["entry_year"] <= 2100:
                        raise LoiNghiepVu("Năm nhập học không hợp lệ.")
                du_lieu["name"] = bat_buoc(mo_hinh.lay_ten(), "Tên")
                kho.luu(bang, {"id": ma}, du_lieu)
            else:
                raise LoiNghiepVu("Danh mục không được hỗ trợ.")
            ghi_nhat_ky(kho, phien, "UPDATE_CATALOG" if ban_cu else "CREATE_CATALOG", bang, ma)

    def gan_mon_chuong_trinh(self, phien, ma_chuong_trinh, ma_hoc_phan, bat_buoc_hoc):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            ct = gd.kho.yeu_cau("program", id=ma_chuong_trinh)
            khoa = gd.kho.yeu_cau("department", id=ct["department_id"])["faculty_id"]
            self.kiem_tra_quyen(gd, phien, "catalog.write", ma_khoa=khoa)
            gd.kho.yeu_cau("course", id=ma_hoc_phan)
            muc = MonChuongTrinh(ma_chuong_trinh, ma_hoc_phan, bool(bat_buoc_hoc))
            gd.kho.luu(
                "curriculum_course",
                dict(program_id=muc.ma_chuong_trinh, course_id=muc.ma_hoc_phan),
                dict(is_required=int(muc.la_bat_buoc())),
            )
            ghi_nhat_ky(gd.kho, phien, "UPDATE_CURRICULUM", "program", ma_chuong_trinh, ma_hoc_phan)

    def mo_lop_hoc_phan(self, phien, ma_hoc_phan, ma_hoc_ky, cau_hinh):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            kho = gd.kho
            self.kiem_tra_quyen(gd, phien, "catalog.write", ma_khoa=khoa_cua_hoc_phan(kho, ma_hoc_phan))
            hp = kho.hoc_phan(ma_hoc_phan)
            kho.hoc_ky(ma_hoc_ky)
            lop = LopHocPhan(
                cau_hinh["id"],
                cau_hinh["lecturer_id"],
                ma_hoc_phan,
                ma_hoc_ky,
                cau_hinh["capacity"],
                tuple(cau_hinh["schedule"]),
            )
            kho.giang_vien(lop.ma_giang_vien)
            if kho.mot("section", id=lop.ma):
                raise LoiNghiepVu("Mã lớp đã tồn tại.")
            for dong in kho.tat_ca("section", term_id=ma_hoc_ky):
                lop_khac = kho.lop_hoc_phan(dong["id"])
                for ca_a in lop.lich_hoc:
                    for ca_b in lop_khac.lich_hoc:
                        if ca_a.trung_lich(ca_b) and (
                            lop.ma_giang_vien == lop_khac.ma_giang_vien
                            or ca_a.phong.casefold() == ca_b.phong.casefold()
                        ):
                            raise LoiNghiepVu("Lịch xung đột giảng viên hoặc phòng học.")
            thanh_phan = [
                ThanhPhanDiem(tao_ma(), lop.ma, ten, trong_so, toi_da)
                for ten, trong_so, toi_da in cau_hinh["components"]
            ]
            if not thanh_phan or len({tp.ten.casefold() for tp in thanh_phan}) != len(thanh_phan):
                raise LoiNghiepVu("Cần ít nhất một thành phần điểm và tên không trùng.")
            if hp.chinh_sach == "REGULAR" and not isclose(sum(tp.trong_so for tp in thanh_phan), 1.0, abs_tol=1e-8):
                raise LoiNghiepVu("BR10: Tổng trọng số phải bằng 1.")
            kho.them(
                "section",
                dict(
                    id=lop.ma,
                    course_id=ma_hoc_phan,
                    term_id=ma_hoc_ky,
                    lecturer_id=lop.ma_giang_vien,
                    capacity=lop.suc_chua,
                    published=0,
                    publish_requested=0,
                ),
            )
            for ca in lop.lich_hoc:
                kho.them(
                    "time_slot",
                    dict(id=tao_ma(), section_id=lop.ma, weekday=ca.thu, start_min=ca.bat_dau, end_min=ca.ket_thuc, room=ca.phong),
                )
            for tp in thanh_phan:
                kho.them(
                    "assessment_component",
                    dict(id=tp.ma, section_id=tp.ma_lop, name=tp.ten, weight=tp.trong_so, max_score=tp.diem_toi_da),
                )
            ghi_nhat_ky(kho, phien, "OPEN_SECTION", "section", lop.ma)
            return lop
