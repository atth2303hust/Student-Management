# CHƯƠNG TRÌNH QUẢN LÝ SINH VIÊN
# Giao diện Tkinter và lưu trữ SQLite

import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# Biến toàn cục lưu trạng thái đăng nhập
DUONG_DAN_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qlsv.db")
conn = None
current_user = ""
current_role = ""
current_mssv = ""
current_name = ""


def ket_noi_db():
    global conn
    conn = sqlite3.connect(DUONG_DAN_DB)
    cur = conn.cursor()

    # Tạo bảng kiểu đơn giản (gộp đăng ký và điểm chung 1 bảng, chưa tách khóa ngoại phức tạp)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tai_khoan (
            username TEXT PRIMARY KEY,
            password TEXT,
            ho_ten TEXT,
            role TEXT,
            mssv TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sinh_vien (
            mssv TEXT PRIMARY KEY,
            ho_ten TEXT,
            nganh TEXT,
            khoa_hoc TEXT,
            trang_thai TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS lop_hoc (
            ma_lop TEXT PRIMARY KEY,
            ten_mon TEXT,
            tin_chi INTEGER,
            giang_vien TEXT,
            lich_hoc TEXT,
            si_so_toi_da INTEGER
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS dang_ky_diem (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mssv TEXT,
            ma_lop TEXT,
            diem_gk REAL,
            diem_ck REAL,
            diem_tong REAL
        )
    """)

    # Thêm dữ liệu mẫu nếu bảng tài khoản đang trống
    cur.execute("SELECT COUNT(*) FROM tai_khoan")
    if cur.fetchone()[0] == 0:
        # Dữ liệu tài khoản mặc định
        ds_tk = [
            ("admin", "Demo@123", "Quản trị hệ thống", "ADMIN", ""),
            ("daotao", "Demo@123", "Đỗ Thanh Hà (Đào tạo)", "ADMIN", ""),
            ("gv01", "Demo@123", "Phạm Hoàng Minh", "GIANG_VIEN", ""),
            ("sv01", "Demo@123", "Nguyễn Minh An", "SINH_VIEN", "202400001"),
            ("sv02", "Demo@123", "Trần Khánh Linh", "SINH_VIEN", "202400002"),
            ("sv03", "Demo@123", "Lê Hải Nam", "SINH_VIEN", "202400003"),
        ]
        cur.executemany("INSERT INTO tai_khoan VALUES (?, ?, ?, ?, ?)", ds_tk)

        ds_sv = [
            ("202400001", "Nguyễn Minh An", "Toán - Tin", "K69", "Đang học"),
            ("202400002", "Trần Khánh Linh", "Toán - Tin", "K69", "Đang học"),
            ("202400003", "Lê Hải Nam", "Kỹ thuật điện", "K69", "Đang học"),
        ]
        cur.executemany("INSERT INTO sinh_vien VALUES (?, ?, ?, ?, ?)", ds_sv)

        ds_lop = [
            ("10101", "Nhập môn lập trình", 3, "Phạm Hoàng Minh", "Thứ 3 (08:00-10:30)", 40),
            ("20201", "Lập trình hướng đối tượng", 3, "Phạm Hoàng Minh", "Thứ 3 (08:00-10:30)", 3),
            ("30101", "Cơ sở dữ liệu", 3, "Phạm Hoàng Minh", "Thứ 4 (08:00-10:30)", 35),
            ("30501", "Cấu trúc dữ liệu", 4, "Phạm Hoàng Minh", "Thứ 5 (08:00-10:30)", 30),
            ("10102", "Mạch điện", 3, "Vũ Mai Anh", "Thứ 3 (13:30-16:00)", 30),
        ]
        cur.executemany("INSERT INTO lop_hoc VALUES (?, ?, ?, ?, ?, ?)", ds_lop)

        ds_dk = [
            ("202400001", "10101", 8.5, 9.0, 8.8),
            ("202400001", "20201", None, None, None),
            ("202400002", "20201", None, None, None),
        ]
        cur.executemany(
            "INSERT INTO dang_ky_diem (mssv, ma_lop, diem_gk, diem_ck, diem_tong) VALUES (?, ?, ?, ?, ?)",
            ds_dk,
        )
        conn.commit()


# ==================== GIAO DIỆN ĐĂNG NHẬP & ĐĂNG KÝ ====================

def xoa_cua_so():
    for widget in root.winfo_children():
        widget.destroy()


def mo_man_hinh_dang_nhap():
    xoa_cua_so()
    root.title("Chương trình Quản lý Sinh viên")
    root.geometry("500x360")

    tk.Label(root, text="CHƯƠNG TRÌNH QUẢN LÝ SINH VIÊN", font=("Arial", 15, "bold")).pack(pady=20)
    tk.Label(root, text="Đăng nhập hệ thống").pack()

    khung = tk.Frame(root)
    khung.pack(pady=15)

    tk.Label(khung, text="Tên đăng nhập:").grid(row=0, column=0, padx=5, pady=8, sticky="e")
    o_user = tk.Entry(khung, width=25)
    o_user.grid(row=0, column=1, padx=5, pady=8)

    tk.Label(khung, text="Mật khẩu:").grid(row=1, column=0, padx=5, pady=8, sticky="e")
    o_pass = tk.Entry(khung, width=25, show="*")
    o_pass.grid(row=1, column=1, padx=5, pady=8)

    def xu_ly_dang_nhap():
        global current_user, current_role, current_mssv, current_name
        u = o_user.get().strip()
        p = o_pass.get().strip()
        if u == "" or p == "":
            messagebox.showwarning("Lỗi", "Vui lòng nhập tài khoản và mật khẩu!")
            return

        cur = conn.cursor()
        cur.execute("SELECT username, ho_ten, role, mssv FROM tai_khoan WHERE username=? AND password=?", (u, p))
        row = cur.fetchone()
        if row:
            current_user = row[0]
            current_name = row[1]
            current_role = row[2]
            current_mssv = row[3] or ""
            mo_man_hinh_chinh()
        else:
            messagebox.showerror("Thất bại", "Sai tên đăng nhập hoặc mật khẩu!")

    def mo_cua_so_dang_ky():
        win = tk.Toplevel(root)
        win.title("Đăng ký tài khoản Sinh viên")
        win.geometry("380x320")

        tk.Label(win, text="ĐĂNG KÝ TÀI KHOẢN MỚI", font=("Arial", 12, "bold")).pack(pady=10)
        f = tk.Frame(win)
        f.pack(pady=5)

        tk.Label(f, text="MSSV:").grid(row=0, column=0, sticky="e", pady=4)
        e_mssv = tk.Entry(f, width=24)
        e_mssv.grid(row=0, column=1, pady=4)

        tk.Label(f, text="Họ tên:").grid(row=1, column=0, sticky="e", pady=4)
        e_ten = tk.Entry(f, width=24)
        e_ten.grid(row=1, column=1, pady=4)

        tk.Label(f, text="Ngành:").grid(row=2, column=0, sticky="e", pady=4)
        e_nganh = ttk.Combobox(f, values=["Toán - Tin", "Kỹ thuật điện"], width=21)
        e_nganh.current(0)
        e_nganh.grid(row=2, column=1, pady=4)

        tk.Label(f, text="Tài khoản:").grid(row=3, column=0, sticky="e", pady=4)
        e_u = tk.Entry(f, width=24)
        e_u.grid(row=3, column=1, pady=4)

        tk.Label(f, text="Mật khẩu:").grid(row=4, column=0, sticky="e", pady=4)
        e_p = tk.Entry(f, width=24, show="*")
        e_p.grid(row=4, column=1, pady=4)

        def luu_dang_ky():
            mssv = e_mssv.get().strip()
            ten = e_ten.get().strip()
            nganh = e_nganh.get().strip()
            u = e_u.get().strip()
            p = e_p.get().strip()

            if not mssv or not ten or not u or not p:
                messagebox.showwarning("Thiếu thông tin", "Hãy nhập đủ các ô!", parent=win)
                return

            cur = conn.cursor()
            cur.execute("SELECT username FROM tai_khoan WHERE username=?", (u,))
            if cur.fetchone():
                messagebox.showerror("Lỗi", "Tài khoản này đã tồn tại!", parent=win)
                return

            cur.execute("SELECT mssv FROM sinh_vien WHERE mssv=?", (mssv,))
            if cur.fetchone():
                messagebox.showerror("Lỗi", "MSSV này đã tồn tại!", parent=win)
                return

            cur.execute("INSERT INTO sinh_vien VALUES (?, ?, ?, ?, ?)", (mssv, ten, nganh, "K69", "Đang học"))
            cur.execute("INSERT INTO tai_khoan VALUES (?, ?, ?, ?, ?)", (u, p, ten, "SINH_VIEN", mssv))
            conn.commit()
            messagebox.showinfo("Thành công", "Đăng ký thành công! Bạn có thể đăng nhập.", parent=win)
            o_user.delete(0, tk.END)
            o_user.insert(0, u)
            win.destroy()

        tk.Button(win, text="Tạo tài khoản", command=luu_dang_ky, width=18).pack(pady=12)

    khung_nut = tk.Frame(root)
    khung_nut.pack(pady=5)
    tk.Button(khung_nut, text="Đăng nhập", width=15, command=xu_ly_dang_nhap).grid(row=0, column=0, padx=5)
    tk.Button(khung_nut, text="Đăng ký SV mới", width=15, command=mo_cua_so_dang_ky).grid(row=0, column=1, padx=5)

    tk.Label(
        root,
        text="Tài khoản mẫu: sv01 / gv01 / daotao / admin  |  Mật khẩu: Demo@123",
        fg="gray",
    ).pack(pady=20)


# ==================== GIAO DIỆN CHÍNH (DÙNG TAB MẶC ĐỊNH) ====================

def mo_man_hinh_chinh():
    xoa_cua_so()
    root.geometry("950x620")

    # Thanh trên cùng
    top = tk.Frame(root)
    top.pack(fill="x", padx=10, pady=6)
    tk.Label(
        top,
        text=f"Xin chào: {current_name} ({current_user}) - Vai trò: {current_role}",
        font=("Arial", 10, "bold"),
    ).pack(side="left")
    tk.Button(top, text="Đăng xuất", command=mo_man_hinh_dang_nhap).pack(side="right")

    tabs = ttk.Notebook(root)
    tabs.pack(fill="both", expand=True, padx=10, pady=5)

    tab_sv = tk.Frame(tabs)
    tab_lop = tk.Frame(tabs)
    tab_diem = tk.Frame(tabs)

    tabs.add(tab_sv, text="1. Quản lý Sinh viên")
    tabs.add(tab_lop, text="2. Lớp học & Đăng ký")
    tabs.add(tab_diem, text="3. Điểm học tập")

    # ---------------- TAB 1: QUẢN LÝ SINH VIÊN ----------------
    f_nhap_sv = tk.Frame(tab_sv)
    f_nhap_sv.pack(fill="x", padx=10, pady=8)

    tk.Label(f_nhap_sv, text="MSSV:").grid(row=0, column=0, padx=3, pady=3)
    e_sv_ma = tk.Entry(f_nhap_sv, width=14)
    e_sv_ma.grid(row=0, column=1, padx=3, pady=3)

    tk.Label(f_nhap_sv, text="Họ tên:").grid(row=0, column=2, padx=3, pady=3)
    e_sv_ten = tk.Entry(f_nhap_sv, width=22)
    e_sv_ten.grid(row=0, column=3, padx=3, pady=3)

    tk.Label(f_nhap_sv, text="Ngành:").grid(row=0, column=4, padx=3, pady=3)
    e_sv_nganh = tk.Entry(f_nhap_sv, width=16)
    e_sv_nganh.insert(0, "Toán - Tin")
    e_sv_nganh.grid(row=0, column=5, padx=3, pady=3)

    tk.Label(f_nhap_sv, text="Khóa:").grid(row=0, column=6, padx=3, pady=3)
    e_sv_khoa = tk.Entry(f_nhap_sv, width=8)
    e_sv_khoa.insert(0, "K69")
    e_sv_khoa.grid(row=0, column=7, padx=3, pady=3)

    bang_sv = ttk.Treeview(
        tab_sv,
        columns=("mssv", "ho_ten", "nganh", "khoa", "trang_thai"),
        show="headings",
        height=14,
    )
    for cot, tieu_de, rong in [
        ("mssv", "MSSV", 110),
        ("ho_ten", "Họ và tên", 220),
        ("nganh", "Ngành", 160),
        ("khoa", "Khóa", 80),
        ("trang_thai", "Trạng thái", 120),
    ]:
        bang_sv.heading(cot, text=tieu_de)
        bang_sv.column(cot, width=rong)
    bang_sv.pack(fill="both", expand=True, padx=10, pady=5)

    def load_sv():
        for item in bang_sv.get_children():
            bang_sv.delete(item)
        cur = conn.cursor()
        if current_role == "SINH_VIEN":
            cur.execute("SELECT * FROM sinh_vien WHERE mssv=?", (current_mssv,))
        else:
            cur.execute("SELECT * FROM sinh_vien")
        for r in cur.fetchall():
            bang_sv.insert("", "end", values=r)

    def chon_dong_sv(event):
        chon = bang_sv.selection()
        if chon:
            gt = bang_sv.item(chon[0])["values"]
            e_sv_ma.delete(0, tk.END)
            e_sv_ma.insert(0, str(gt[0]))
            e_sv_ten.delete(0, tk.END)
            e_sv_ten.insert(0, str(gt[1]))
            e_sv_nganh.delete(0, tk.END)
            e_sv_nganh.insert(0, str(gt[2]))
            e_sv_khoa.delete(0, tk.END)
            e_sv_khoa.insert(0, str(gt[3]))

    bang_sv.bind("<<TreeviewSelect>>", chon_dong_sv)

    def them_sv():
        if current_role != "ADMIN":
            messagebox.showwarning("Không có quyền", "Chỉ Admin/Đào tạo mới được thêm sinh viên!")
            return
        ma = e_sv_ma.get().strip()
        ten = e_sv_ten.get().strip()
        nganh = e_sv_nganh.get().strip()
        khoa = e_sv_khoa.get().strip()
        if not ma or not ten:
            messagebox.showwarning("Lỗi", "Nhập đủ MSSV và Họ tên!")
            return
        try:
            conn.cursor().execute("INSERT INTO sinh_vien VALUES (?, ?, ?, ?, 'Đang học')", (ma, ten, nganh, khoa))
            conn.commit()
            load_sv()
            messagebox.showinfo("OK", "Đã thêm sinh viên!")
        except sqlite3.IntegrityError:
            messagebox.showerror("Lỗi", "Trùng MSSV!")

    def sua_sv():
        if current_role != "ADMIN":
            messagebox.showwarning("Không có quyền", "Chỉ Admin/Đào tạo mới được sửa sinh viên!")
            return
        ma = e_sv_ma.get().strip()
        ten = e_sv_ten.get().strip()
        nganh = e_sv_nganh.get().strip()
        khoa = e_sv_khoa.get().strip()
        conn.cursor().execute(
            "UPDATE sinh_vien SET ho_ten=?, nganh=?, khoa_hoc=? WHERE mssv=?",
            (ten, nganh, khoa, ma),
        )
        conn.commit()
        load_sv()
        messagebox.showinfo("OK", "Đã cập nhật!")

    def xoa_sv():
        if current_role != "ADMIN":
            messagebox.showwarning("Không có quyền", "Chỉ Admin/Đào tạo mới được xóa sinh viên!")
            return
        ma = e_sv_ma.get().strip()
        if not ma:
            return
        if messagebox.askyesno("Xác nhận", f"Xóa sinh viên {ma}?"):
            conn.cursor().execute("DELETE FROM sinh_vien WHERE mssv=?", (ma,))
            conn.cursor().execute("DELETE FROM dang_ky_diem WHERE mssv=?", (ma,))
            conn.commit()
            load_sv()

    f_nut_sv = tk.Frame(tab_sv)
    f_nut_sv.pack(pady=6)
    tk.Button(f_nut_sv, text="Thêm SV", width=12, command=them_sv).grid(row=0, column=0, padx=4)
    tk.Button(f_nut_sv, text="Sửa SV", width=12, command=sua_sv).grid(row=0, column=1, padx=4)
    tk.Button(f_nut_sv, text="Xóa SV", width=12, command=xoa_sv).grid(row=0, column=2, padx=4)
    tk.Button(f_nut_sv, text="Làm mới", width=12, command=load_sv).grid(row=0, column=3, padx=4)

    # ---------------- TAB 2: LỚP HỌC & ĐĂNG KÝ ----------------
    tk.Label(tab_lop, text="Danh sách lớp học đang mở:", font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=4)
    bang_lop = ttk.Treeview(
        tab_lop,
        columns=("ma_lop", "ten_mon", "tc", "gv", "lich", "si_so"),
        show="headings",
        height=8,
    )
    for cot, tieu_de, rong in [
        ("ma_lop", "Mã lớp", 80),
        ("ten_mon", "Tên môn học", 220),
        ("tc", "Tín chỉ", 70),
        ("gv", "Giảng viên", 170),
        ("lich", "Lịch học", 180),
        ("si_so", "Đã ĐK / Tối đa", 110),
    ]:
        bang_lop.heading(cot, text=tieu_de)
        bang_lop.column(cot, width=rong)
    bang_lop.pack(fill="x", padx=10)

    f_nut_lop = tk.Frame(tab_lop)
    f_nut_lop.pack(pady=6)

    tk.Label(tab_lop, text="Danh sách lớp đã đăng ký:", font=("Arial", 10, "bold")).pack(anchor="w", padx=10, pady=4)
    bang_dk = ttk.Treeview(
        tab_lop,
        columns=("id", "mssv", "ma_lop", "ten_mon", "lich"),
        show="headings",
        height=7,
    )
    for cot, tieu_de, rong in [
        ("id", "ID", 50),
        ("mssv", "MSSV", 110),
        ("ma_lop", "Mã lớp", 90),
        ("ten_mon", "Tên môn học", 250),
        ("lich", "Lịch học", 200),
    ]:
        bang_dk.heading(cot, text=tieu_de)
        bang_dk.column(cot, width=rong)
    bang_dk.pack(fill="both", expand=True, padx=10, pady=4)

    def load_lop_va_dk():
        for item in bang_lop.get_children():
            bang_lop.delete(item)
        cur = conn.cursor()
        cur.execute("SELECT ma_lop, ten_mon, tin_chi, giang_vien, lich_hoc, si_so_toi_da FROM lop_hoc")
        for r in cur.fetchall():
            cur.execute("SELECT COUNT(*) FROM dang_ky_diem WHERE ma_lop=?", (r[0],))
            da_dk = cur.fetchone()[0]
            bang_lop.insert("", "end", values=(r[0], r[1], r[2], r[3], r[4], f"{da_dk}/{r[5]}"))

        for item in bang_dk.get_children():
            bang_dk.delete(item)
        if current_role == "SINH_VIEN":
            cur.execute("""
                SELECT d.id, d.mssv, d.ma_lop, l.ten_mon, l.lich_hoc
                FROM dang_ky_diem d JOIN lop_hoc l ON d.ma_lop = l.ma_lop
                WHERE d.mssv=?
            """, (current_mssv,))
        else:
            cur.execute("""
                SELECT d.id, d.mssv, d.ma_lop, l.ten_mon, l.lich_hoc
                FROM dang_ky_diem d JOIN lop_hoc l ON d.ma_lop = l.ma_lop
            """)
        for r in cur.fetchall():
            bang_dk.insert("", "end", values=r)

    def dang_ky_mon():
        if current_role != "SINH_VIEN":
            messagebox.showwarning("Chú ý", "Chức năng đăng ký môn dành cho tài khoản Sinh viên!")
            return
        chon = bang_lop.selection()
        if not chon:
            messagebox.showwarning("Chú ý", "Hãy chọn 1 lớp ở bảng trên để đăng ký!")
            return
        ma_lop = str(bang_lop.item(chon[0])["values"][0])
        cur = conn.cursor()

        # Kiểm tra trùng đăng ký
        cur.execute("SELECT id FROM dang_ky_diem WHERE mssv=? AND ma_lop=?", (current_mssv, ma_lop))
        if cur.fetchone():
            messagebox.showerror("Lỗi", "Bạn đã đăng ký lớp này rồi!")
            return

        # Kiểm tra sĩ số
        cur.execute("SELECT si_so_toi_da FROM lop_hoc WHERE ma_lop=?", (ma_lop,))
        toi_da = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM dang_ky_diem WHERE ma_lop=?", (ma_lop,))
        hien_co = cur.fetchone()[0]
        if hien_co >= toi_da:
            messagebox.showerror("Hết chỗ", "Lớp học này đã đủ sĩ số!")
            return

        cur.execute(
            "INSERT INTO dang_ky_diem (mssv, ma_lop, diem_gk, diem_ck, diem_tong) VALUES (?, ?, NULL, NULL, NULL)",
            (current_mssv, ma_lop),
        )
        conn.commit()
        load_lop_va_dk()
        load_diem()
        messagebox.showinfo("Thành công", f"Đã đăng ký lớp {ma_lop}!")

    def huy_dang_ky():
        if current_role != "SINH_VIEN":
            messagebox.showwarning("Chú ý", "Chỉ sinh viên mới hủy lớp của mình!")
            return
        chon = bang_dk.selection()
        if not chon:
            messagebox.showwarning("Chú ý", "Hãy chọn 1 lớp ở bảng dưới để hủy!")
            return
        id_dk = bang_dk.item(chon[0])["values"][0]
        cur = conn.cursor()
        cur.execute("SELECT diem_tong FROM dang_ky_diem WHERE id=?", (id_dk,))
        dong = cur.fetchone()
        if dong and dong[0] is not None:
            messagebox.showerror("Lỗi", "Lớp đã có điểm không thể hủy!")
            return
        cur.execute("DELETE FROM dang_ky_diem WHERE id=?", (id_dk,))
        conn.commit()
        load_lop_va_dk()
        load_diem()
        messagebox.showinfo("OK", "Đã hủy đăng ký lớp!")

    tk.Button(f_nut_lop, text="Đăng ký lớp đã chọn", width=20, command=dang_ky_mon).grid(row=0, column=0, padx=5)
    tk.Button(f_nut_lop, text="Hủy lớp đã chọn", width=18, command=huy_dang_ky).grid(row=0, column=1, padx=5)
    tk.Button(f_nut_lop, text="Làm mới", width=12, command=load_lop_va_dk).grid(row=0, column=2, padx=5)

    # ---------------- TAB 3: ĐIỂM HỌC TẬP ----------------
    f_nhap_diem = tk.Frame(tab_diem)
    f_nhap_diem.pack(fill="x", padx=10, pady=8)

    tk.Label(f_nhap_diem, text="Điểm Giữa kỳ (40%):").grid(row=0, column=0, padx=4)
    e_gk = tk.Entry(f_nhap_diem, width=10)
    e_gk.grid(row=0, column=1, padx=4)

    tk.Label(f_nhap_diem, text="Điểm Cuối kỳ (60%):").grid(row=0, column=2, padx=4)
    e_ck = tk.Entry(f_nhap_diem, width=10)
    e_ck.grid(row=0, column=3, padx=4)

    lbl_tb = tk.Label(tab_diem, text="Điểm trung bình: --", font=("Arial", 10, "bold"), fg="blue")
    lbl_tb.pack(anchor="w", padx=10)

    bang_diem = ttk.Treeview(
        tab_diem,
        columns=("id", "mssv", "ho_ten", "ma_lop", "ten_mon", "gk", "ck", "tong"),
        show="headings",
        height=14,
    )
    for cot, tieu_de, rong in [
        ("id", "ID", 45),
        ("mssv", "MSSV", 100),
        ("ho_ten", "Họ tên", 180),
        ("ma_lop", "Mã lớp", 80),
        ("ten_mon", "Môn học", 200),
        ("gk", "Giữa kỳ", 80),
        ("ck", "Cuối kỳ", 80),
        ("tong", "Tổng kết", 90),
    ]:
        bang_diem.heading(cot, text=tieu_de)
        bang_diem.column(cot, width=rong)
    bang_diem.pack(fill="both", expand=True, padx=10, pady=5)

    def load_diem():
        for item in bang_diem.get_children():
            bang_diem.delete(item)
        cur = conn.cursor()
        if current_role == "SINH_VIEN":
            cur.execute("""
                SELECT d.id, d.mssv, s.ho_ten, d.ma_lop, l.ten_mon, d.diem_gk, d.diem_ck, d.diem_tong
                FROM dang_ky_diem d
                JOIN sinh_vien s ON d.mssv = s.mssv
                JOIN lop_hoc l ON d.ma_lop = l.ma_lop
                WHERE d.mssv=?
            """, (current_mssv,))
        else:
            cur.execute("""
                SELECT d.id, d.mssv, s.ho_ten, d.ma_lop, l.ten_mon, d.diem_gk, d.diem_ck, d.diem_tong
                FROM dang_ky_diem d
                JOIN sinh_vien s ON d.mssv = s.mssv
                JOIN lop_hoc l ON d.ma_lop = l.ma_lop
            """)
        ds_tong = []
        for r in cur.fetchall():
            gk = "" if r[5] is None else r[5]
            ck = "" if r[6] is None else r[6]
            tong = "" if r[7] is None else r[7]
            if r[7] is not None:
                ds_tong.append(r[7])
            bang_diem.insert("", "end", values=(r[0], r[1], r[2], r[3], r[4], gk, ck, tong))

        if ds_tong:
            tb = round(sum(ds_tong) / len(ds_tong), 2)
            lbl_tb.config(text=f"Điểm trung bình các môn đã có điểm (thang 10): {tb}")
        else:
            lbl_tb.config(text="Điểm trung bình: Chưa có môn nào có điểm")

    def luu_diem():
        if current_role == "SINH_VIEN":
            messagebox.showwarning("Không có quyền", "Sinh viên không được phép sửa điểm!")
            return
        chon = bang_diem.selection()
        if not chon:
            messagebox.showwarning("Chú ý", "Chọn 1 dòng sinh viên bên dưới để nhập điểm!")
            return
        try:
            gk = float(e_gk.get().strip())
            ck = float(e_ck.get().strip())
        except ValueError:
            messagebox.showerror("Lỗi", "Điểm phải là số!")
            return
        if gk < 0 or gk > 10 or ck < 0 or ck > 10:
            messagebox.showerror("Lỗi", "Điểm phải nằm trong khoảng 0 đến 10!")
            return

        tong = round(gk * 0.4 + ck * 0.6, 2)
        id_dk = bang_diem.item(chon[0])["values"][0]
        conn.cursor().execute(
            "UPDATE dang_ky_diem SET diem_gk=?, diem_ck=?, diem_tong=? WHERE id=?",
            (gk, ck, tong, id_dk),
        )
        conn.commit()
        load_diem()
        messagebox.showinfo("OK", f"Đã lưu điểm! Tổng kết = {tong}")

    tk.Button(f_nhap_diem, text="Lưu điểm dòng chọn", command=luu_diem).grid(row=0, column=4, padx=8)
    tk.Button(f_nhap_diem, text="Làm mới", command=load_diem).grid(row=0, column=5, padx=4)

    load_sv()
    load_lop_va_dk()
    load_diem()


if __name__ == "__main__":
    ket_noi_db()
    root = tk.Tk()
    mo_man_hinh_dang_nhap()
    root.mainloop()
