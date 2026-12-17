"""Khởi tạo dữ liệu minh họa và tài khoản quản trị ban đầu."""
from datetime import datetime, timedelta
from uuid import uuid4

from src.model import LoiNghiepVu
from src.services.BaoMat import QUYEN_MAC_DINH, TEN_VAI_TRO, bam_mat_khau


def khoi_tao_du_lieu_mau(csdl):
    with csdl.mo_giao_dich(ghi=True) as gd:
        kho = gd.kho
        if kho.tat_ca("account"):
            return

        def them(bang, **gia_tri):
            kho.them(bang, gia_tri)

        hom_nay = datetime.now().replace(microsecond=0)
        them("faculty", id="FIT", name="Khoa Toán – Tin")
        them("faculty", id="FEE", name="Khoa Điện")
        them("department", id="CS", name="Tin học", faculty_id="FIT")
        them("department", id="EE", name="Điện", faculty_id="FEE")
        them("program", id="MI", name="Toán – Tin", department_id="CS")
        them("program", id="EL", name="Kỹ thuật điện", department_id="EE")
        them("cohort", id="K69", name="Khóa 69", entry_year=2024)
        for ma, ho_ten in [
            ("SV01", "Nguyễn Minh An"),
            ("SV02", "Trần Khánh Linh"),
            ("SV03", "Lê Hải Nam"),
            ("GV01", "Phạm Hoàng Minh"),
            ("GV02", "Vũ Mai Anh"),
            ("CB01", "Đỗ Thanh Hà"),
            ("QT01", "Quản trị hệ thống"),
        ]:
            them("person", id=ma, full_name=ho_ten)
        for ma, mssv, chuong_trinh in [("SV01", "202400001", "MI"), ("SV02", "202400002", "MI"), ("SV03", "202400003", "EL")]:
            them("student", id=ma, student_code=mssv, program_id=chuong_trinh, cohort_id="K69", status="ACTIVE")
        them("lecturer", id="GV01", lecturer_code="GV001", department_id="CS")
        them("lecturer", id="GV02", lecturer_code="GV002", department_id="EE")
        for ma, ten, tc, bo_mon, chinh_sach in [
            ("MI101", "Nhập môn lập trình", 3, "CS", "REGULAR"),
            ("MI202", "Lập trình hướng đối tượng", 3, "CS", "REGULAR"),
            ("MI301", "Cơ sở dữ liệu", 3, "CS", "REGULAR"),
            ("MI305", "Cấu trúc dữ liệu", 4, "CS", "REGULAR"),
            ("MI400", "Kỹ năng học thuật", 2, "CS", "PASS_FAIL"),
            ("EE101", "Mạch điện", 3, "EE", "REGULAR"),
        ]:
            them("course", id=ma, name=ten, credits=tc, department_id=bo_mon, policy=chinh_sach)
            them("curriculum_course", program_id="MI" if bo_mon == "CS" else "EL", course_id=ma, is_required=1)
        them("course_prerequisite", course_id="MI305", prerequisite_id="MI101")
        for ma, ten, bat_dau, ket_thuc, han_rut, toi_da in [
            ("HK_TRUOC", "Học kỳ trước", -210, -190, -180, 24),
            ("HK_HIENTAI", "Học kỳ hiện tại", -30, 30, 45, 18),
        ]:
            them(
                "term",
                id=ma,
                name=ten,
                enroll_from=(hom_nay + timedelta(days=bat_dau)).isoformat(),
                enroll_to=(hom_nay + timedelta(days=ket_thuc)).isoformat(),
                withdraw_until=(hom_nay + timedelta(days=han_rut)).isoformat(),
                max_credits=toi_da,
            )
        for ma, hp, hk, gv, suc_chua, thu, bd, kt, phong, cong_bo in [
            ("10101", "MI101", "HK_TRUOC", "GV01", 40, 2, 480, 630, "D3-201", 1),
            ("20201", "MI202", "HK_HIENTAI", "GV01", 3, 2, 480, 630, "D3-201", 0),
            ("30101", "MI301", "HK_HIENTAI", "GV01", 35, 3, 480, 630, "D3-202", 0),
            ("30501", "MI305", "HK_HIENTAI", "GV01", 30, 4, 480, 630, "D3-203", 0),
            ("40001", "MI400", "HK_HIENTAI", "GV01", 1, 5, 480, 600, "D3-201", 0),
            ("10102", "EE101", "HK_HIENTAI", "GV02", 30, 2, 480, 630, "C2-101", 0),
        ]:
            them(
                "section",
                id=ma,
                course_id=hp,
                term_id=hk,
                lecturer_id=gv,
                capacity=suc_chua,
                published=cong_bo,
                publish_requested=0,
                published_at=(hom_nay - timedelta(days=60)).isoformat() if cong_bo else None,
            )
            them("time_slot", id=ma + "-slot", section_id=ma, weekday=thu, start_min=bd, end_min=kt, room=phong)
            for hau_to, ten_tp, trong_so in [("GK", "Giữa kỳ", 0.4), ("CK", "Cuối kỳ", 0.6)]:
                them("assessment_component", id=ma + "-" + hau_to, section_id=ma, name=ten_tp, weight=trong_so, max_score=10)
        for ma, sv, lop, cong_bo in [("E001", "SV01", "10101", True), ("E002", "SV01", "20201", False), ("E003", "SV02", "20201", False)]:
            them(
                "enrollment",
                id=ma,
                student_id=sv,
                section_id=lop,
                status="ACTIVE",
                active_key=1,
                enrolled_at=(hom_nay - timedelta(days=5 if not cong_bo else 200)).isoformat(),
            )
            if cong_bo:
                them("grade_record", enrollment_id=ma, published=1, total=8.8, grade_point=4.0, is_pass=1)
                them("grade_score", enrollment_id=ma, component_id="10101-GK", score=8.5)
                them("grade_score", enrollment_id=ma, component_id="10101-CK", score=9.0)
        for ma_vt, ds_quyen in QUYEN_MAC_DINH.items():
            them("role", id=ma_vt, name=TEN_VAI_TRO[ma_vt])
            for q in ds_quyen:
                if not kho.mot("permission", id=q):
                    them("permission", id=q, code=q)
                them("role_permission", role_id=ma_vt, permission_id=q)
        mat_khau_bam = bam_mat_khau("Demo@123")
        for nguoi, ten_dn, vt, pham_vi in [
            ("SV01", "sv01", "STUDENT", "self"),
            ("SV02", "sv02", "STUDENT", "self"),
            ("SV03", "sv03", "STUDENT", "self"),
            ("GV01", "gv01", "LECTURER", "assigned"),
            ("GV02", "gv02", "LECTURER", "assigned"),
            ("CB01", "daotao", "REGISTRAR", "all"),
            ("CB01", "daotao_fit", "REGISTRAR", "faculty:FIT"),
            ("QT01", "admin", "ADMIN", "all"),
        ]:
            them("account", id=ten_dn, person_id=nguoi, username=ten_dn, password_hash=mat_khau_bam, is_locked=0)
            them("account_role", account_id=ten_dn, role_id=vt, scope=pham_vi)
        them("academic_progress", student_id="SV01", gpa=4.0, earned_credits=3, updated_at=hom_nay.isoformat())
        them(
            "notification",
            id="E001-grade",
            student_id="SV01",
            message="Đã công bố điểm học phần Nhập môn lập trình.",
            created_at=(hom_nay - timedelta(days=60)).isoformat(),
        )


def khoi_tao_quan_tri(csdl, ten_dang_nhap, mat_khau, ho_ten):
    """Khởi tạo tài khoản quản trị trên CSDL rỗng, không dùng mật khẩu demo."""
    with csdl.mo_giao_dich(ghi=True) as gd:
        kho = gd.kho
        if kho.tat_ca("account"):
            raise LoiNghiepVu("CSDL đã có tài khoản.")
        ma = uuid4().hex
        kho.them("person", dict(id=ma, full_name=ho_ten))
        for ma_vt, ds_quyen in QUYEN_MAC_DINH.items():
            kho.them("role", dict(id=ma_vt, name=TEN_VAI_TRO[ma_vt]))
            for q in ds_quyen:
                if not kho.mot("permission", id=q):
                    kho.them("permission", dict(id=q, code=q))
                kho.them("role_permission", dict(role_id=ma_vt, permission_id=q))
        kho.them(
            "account",
            dict(
                id=ma,
                person_id=ma,
                username=ten_dang_nhap.lower().strip(),
                password_hash=bam_mat_khau(mat_khau),
                is_locked=0,
            ),
        )
        kho.them("account_role", dict(account_id=ma, role_id="ADMIN", scope="all"))


class KhoiTaoDuLieu:
    du_lieu_mau = staticmethod(khoi_tao_du_lieu_mau)
    quan_tri = staticmethod(khoi_tao_quan_tri)
