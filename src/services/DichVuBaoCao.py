"""Dịch vụ thống kê và xuất báo cáo học vụ (UC09)."""
from src.model import LoiNghiepVu
from src.services.BaoMat import khoa_cua_hoc_phan
from src.services.DichVuCoBan import DichVuCoBan


class DichVuBaoCao(DichVuCoBan):
    def __init__(self, csdl, quan_ly_phien, cac_nha_may, dich_vu_phan_quyen=None):
        super().__init__(csdl, quan_ly_phien, dich_vu_phan_quyen)
        self.cac_nha_may = cac_nha_may

    def lay_du_lieu(self, phien, bo_loc):
        with self.csdl.mo_giao_dich() as gd:
            quyen = self.quan_ly_phien.lay_quyen(gd.kho, phien)
            if "report.export" not in quyen:
                raise LoiNghiepVu("Bạn không có quyền báo cáo.")
            if bo_loc.get("section_id"):
                lop = gd.kho.lop_hoc_phan(bo_loc["section_id"])
                khoa_lop = khoa_cua_hoc_phan(gd.kho, lop.ma_hoc_phan)
                self.kiem_tra_quyen(gd, phien, "report.export", ma_khoa=khoa_lop, ma_lop=lop.ma)
                if bo_loc.get("faculty_id") and bo_loc["faculty_id"] != khoa_lop:
                    self.kiem_tra_quyen(gd, phien, "report.export", ma_khoa=bo_loc["faculty_id"])
            elif bo_loc.get("faculty_id"):
                self.kiem_tra_quyen(gd, phien, "report.export", ma_khoa=bo_loc["faculty_id"])
            cac_dong = []
            for dong in gd.kho.tat_ca("section"):
                lop = gd.kho.lop_hoc_phan(dong["id"])
                khoa = khoa_cua_hoc_phan(gd.kho, lop.ma_hoc_phan)
                if not self.co_quyen(gd, phien, "report.export", ma_khoa=khoa, ma_lop=lop.ma):
                    continue
                if any(
                    bo_loc.get(k) and bo_loc[k] != gia_tri
                    for k, gia_tri in (("section_id", lop.ma), ("term_id", lop.ma_hoc_ky), ("faculty_id", khoa))
                ):
                    continue
                hp = gd.kho.hoc_phan(lop.ma_hoc_phan)
                dang_hoc = gd.kho.tat_ca("enrollment", section_id=lop.ma, status="ACTIVE")
                ho_so_diem = [gd.diem.lay(e["id"]) for e in dang_hoc]
                ket_qua = [g.ket_qua for g in ho_so_diem if g.da_cong_bo]
                cac_dong.append(
                    [lop.ma, hp.ten, lop.ma_hoc_ky, khoa, lop.suc_chua, len(dang_hoc), len(ket_qua), sum(x.dat for x in ket_qua)]
                )
            return ["Mã lớp", "Học phần", "Học kỳ", "Khoa", "Sức chứa", "Ghi danh", "Có điểm", "Đạt"], cac_dong

    def xuat_bao_cao(self, phien, bo_loc, dinh_dang, duong_dan):
        nha_may = self.cac_nha_may.get(dinh_dang.lower()) if isinstance(dinh_dang, str) else None
        if nha_may is None:
            raise LoiNghiepVu("Định dạng báo cáo không được hỗ trợ.")
        return nha_may.tao_bo_xuat().xuat(self.lay_du_lieu(phien, bo_loc), duong_dan)
