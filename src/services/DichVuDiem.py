"""Dịch vụ nhập điểm, đề nghị và công bố điểm (UC06, UC07) + Observer."""
from datetime import datetime
import logging

from src.model import LoiNghiepVu, TrangThaiDangKy
from src.services.DichVuCoBan import DichVuCoBan, ghi_nhat_ky, hien_tai
from src.model import ThongBao
from src.services.BaoMat import khoa_cua_hoc_phan
from src.services.DichVuBangDiem import lay_bang_diem
from src.services.SuKienCongBoDiem import SuKienCongBoDiem


class DichVuDiem(DichVuCoBan):
    def __init__(self, csdl, quan_ly_phien, chinh_sach, kenh_su_kien, dich_vu_phan_quyen=None):
        super().__init__(csdl, quan_ly_phien, dich_vu_phan_quyen)
        self.chinh_sach = chinh_sach
        self.kenh_su_kien = kenh_su_kien

    def _quyen_lop(self, gd, phien, ma_lop, hanh_dong):
        lop = gd.kho.lop_hoc_phan(ma_lop)
        self.kiem_tra_quyen(
            gd,
            phien,
            hanh_dong,
            ma_giang_vien=lop.ma_giang_vien,
            ma_khoa=khoa_cua_hoc_phan(gd.kho, lop.ma_hoc_phan),
            ma_lop=lop.ma,
        )
        return lop

    def lay_so_diem(self, phien, ma_lop):
        with self.csdl.mo_giao_dich() as gd:
            lop = self._quyen_lop(gd, phien, ma_lop, "grade.read")
            cac_dong = []
            for dong in gd.kho.tat_ca("enrollment", section_id=lop.ma, status="ACTIVE"):
                sv = gd.kho.sinh_vien(dong["student_id"])
                ho_so = gd.diem.lay(dong["id"])
                cac_dong.append(
                    dict(
                        id=dong["id"],
                        student=sv.ten_hien_thi(),
                        scores=dict(ho_so.diem_thanh_phan),
                        result=ho_so.ket_qua,
                        published=ho_so.da_cong_bo,
                    )
                )
            return lop, gd.kho.thanh_phan_diem(ma_lop), cac_dong

    def nhap_diem(self, phien, ma_dang_ky, ma_thanh_phan, diem):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            dk = gd.kho.dang_ky_hoc_phan(ma_dang_ky)
            lop = self._quyen_lop(gd, phien, dk.ma_lop, "grade.write")
            if lop.da_cong_bo or lop.da_de_nghi_cong_bo or dk.trang_thai != TrangThaiDangKy.DANG_HOC:
                raise LoiNghiepVu("Lượt học không hiệu lực hoặc lớp đã chốt.")
            cac_muc = {tp.ma: tp for tp in gd.kho.thanh_phan_diem(lop.ma)}
            if ma_thanh_phan not in cac_muc:
                raise LoiNghiepVu("BR09: Thành phần điểm không thuộc lớp.")
            ho_so = gd.diem.lay(dk.ma)
            diem_cu = ho_so.diem_thanh_phan.get(ma_thanh_phan)
            try:
                diem_so = float(diem)
            except (TypeError, ValueError, OverflowError) as exc:
                raise LoiNghiepVu("BR09: Điểm phải là số hợp lệ.") from exc
            ho_so.dat_diem(cac_muc[ma_thanh_phan], diem_so)
            gd.diem.luu(ho_so)
            ghi_nhat_ky(gd.kho, phien, "SAVE_GRADE", "enrollment", dk.ma, f"{cac_muc[ma_thanh_phan].ten}: {diem_cu} -> {diem}")

    def _danh_gia_ca_lop(self, gd, lop):
        if lop.da_cong_bo:
            raise LoiNghiepVu("Lớp đã công bố điểm.")
        thanh_phan = gd.kho.thanh_phan_diem(lop.ma)
        if not thanh_phan:
            raise LoiNghiepVu("BR09: Lớp chưa có cấu hình đánh giá.")
        cs = self.chinh_sach[gd.kho.hoc_phan(lop.ma_hoc_phan).chinh_sach]
        ket_qua_ds = []
        for dong in gd.kho.tat_ca("enrollment", section_id=lop.ma, status="ACTIVE"):
            ho_so = gd.diem.lay(dong["id"])
            if any(tp.ma not in ho_so.diem_thanh_phan or not tp.hop_le_diem(ho_so.diem_thanh_phan[tp.ma]) for tp in thanh_phan):
                raise LoiNghiepVu("BR09: Thiếu điểm hoặc sai thang điểm của " + gd.kho.sinh_vien(dong["student_id"]).ten_hien_thi())
            kq = cs.tinh_diem(
                {tp.ma: 10 * ho_so.diem_thanh_phan[tp.ma] / tp.diem_toi_da for tp in thanh_phan},
                {tp.ma: tp.trong_so for tp in thanh_phan},
            )
            ket_qua_ds.append((ho_so, kq))
        if not ket_qua_ds:
            raise LoiNghiepVu("Lớp chưa có lượt học hiệu lực.")
        return ket_qua_ds

    def de_nghi_cong_bo(self, phien, ma_lop):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            lop = self._quyen_lop(gd, phien, ma_lop, "grade.request")
            self._danh_gia_ca_lop(gd, lop)
            if lop.da_de_nghi_cong_bo:
                raise LoiNghiepVu("Lớp đã gửi đề nghị công bố.")
            gd.kho.cap_nhat("section", {"publish_requested": 1}, id=lop.ma)
            ghi_nhat_ky(gd.kho, phien, "REQUEST_PUBLISH", "section", lop.ma)

    def cong_bo_diem(self, phien, ma_lop):
        moc_thoi_gian = hien_tai()
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            lop = self._quyen_lop(gd, phien, ma_lop, "grade.publish")
            for ho_so, kq in self._danh_gia_ca_lop(gd, lop):
                ho_so.cong_bo(kq)
                gd.diem.luu(ho_so)
                ghi_nhat_ky(
                    gd.kho,
                    phien,
                    "PUBLISH_GRADE",
                    "enrollment",
                    ho_so.ma_dang_ky,
                    f"total={kq.tong_diem}; point={kq.diem_he_4}; pass={kq.dat}",
                )
            gd.kho.cap_nhat("section", dict(published=1, publish_requested=0, published_at=moc_thoi_gian.isoformat()), id=lop.ma)
            ghi_nhat_ky(gd.kho, phien, "PUBLISH_SECTION", "section", lop.ma)
            gd.kho.them("pending_grade_event", dict(section_id=lop.ma, published_at=moc_thoi_gian.isoformat()))
        return self._phat_su_kien(SuKienCongBoDiem(ma_lop, moc_thoi_gian))

    def _phat_su_kien(self, su_kien):
        canh_bao = self.kenh_su_kien.phat_su_kien(su_kien)
        if not canh_bao:
            try:
                with self.csdl.mo_giao_dich(ghi=True) as gd:
                    gd.kho.xoa("pending_grade_event", section_id=su_kien.ma_lop)
            except Exception:
                logging.exception("Không thể xác nhận sự kiện đã xử lý")
                canh_bao.append("EventDelivery")
        return canh_bao

    def phuc_hoi_su_kien(self):
        with self.csdl.mo_giao_dich() as gd:
            cac_su_kien = gd.kho.tat_ca("pending_grade_event")
        for dong in cac_su_kien:
            self._phat_su_kien(SuKienCongBoDiem(dong["section_id"], datetime.fromisoformat(dong["published_at"])))


class BoXuLyThongBao:
    def __init__(self, csdl):
        self.csdl = csdl

    def xu_ly(self, su_kien):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            kho = gd.kho
            lop = kho.lop_hoc_phan(su_kien.ma_lop)
            for dk in kho.tat_ca("enrollment", section_id=lop.ma, status="ACTIVE"):
                tb = ThongBao(
                    f"{dk['id']}-grade",
                    dk["student_id"],
                    f"Đã công bố điểm lớp {lop.ma} - {kho.hoc_phan(lop.ma_hoc_phan).ten}.",
                    su_kien.thoi_diem_cong_bo,
                )
                if not kho.mot("notification", id=tb.ma):
                    kho.them(
                        "notification",
                        dict(id=tb.ma, student_id=tb.ma_sinh_vien, message=tb.noi_dung, created_at=tb.thoi_diem_tao.isoformat()),
                    )


class BoXuLyTienDo:
    def __init__(self, csdl):
        self.csdl = csdl

    def xu_ly(self, su_kien):
        with self.csdl.mo_giao_dich(ghi=True) as gd:
            for dk in gd.kho.tat_ca("enrollment", section_id=su_kien.ma_lop, status="ACTIVE"):
                bd = lay_bang_diem(gd, dk["student_id"])
                gd.kho.luu(
                    "academic_progress",
                    {"student_id": dk["student_id"]},
                    dict(gpa=bd.tinh_gpa(), earned_credits=bd.tin_chi_tich_luy(), updated_at=hien_tai().isoformat()),
                )
