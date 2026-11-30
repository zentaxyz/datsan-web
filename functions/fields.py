from database import connect_sqlite

# Phiếu có trạng thái này (TT03 = Hủy) thì không còn giữ sân
TRANG_THAI_HUY = "TT03"


class Fields:
    # Lấy tất cả sân (kèm loại sân và giá theo giờ)
    def get_fields(self):
        conn = connect_sqlite()
        try:
            cursor = conn.execute(
                """
                SELECT
                    s.MaSan,
                    s.TenSan,
                    l.MaLoaiSan,
                    l.TenLoaiSan,
                    l.GiaTheoGio
                FROM San s
                JOIN LoaiSan l ON s.MaLoaiSan = l.MaLoaiSan
                ORDER BY s.MaSan
                """
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    # Lấy 1 sân theo mã, không có thì trả về None
    def get_field_by_id(self, ma_san):
        conn = connect_sqlite()
        try:
            cursor = conn.execute(
                """
                SELECT
                    s.MaSan,
                    s.TenSan,
                    l.MaLoaiSan,
                    l.TenLoaiSan,
                    l.GiaTheoGio
                FROM San s
                JOIN LoaiSan l ON s.MaLoaiSan = l.MaLoaiSan
                WHERE s.MaSan = ?
                """,
                (ma_san,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

        finally:
            conn.close()

    # Lấy các sân theo loại sân
    def get_fields_by_type(self, ma_loai_san):
        conn = connect_sqlite()
        try:
            cursor = conn.execute(
                """
                SELECT
                    s.MaSan,
                    s.TenSan,
                    l.MaLoaiSan,
                    l.TenLoaiSan,
                    l.GiaTheoGio
                FROM San s
                JOIN LoaiSan l ON s.MaLoaiSan = l.MaLoaiSan
                WHERE s.MaLoaiSan = ?
                ORDER BY s.MaSan
                """,
                (ma_loai_san,),
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    # Tìm sân theo tên (tìm gần đúng)
    def search_fields_by_name(self, keyword):
        conn = connect_sqlite()
        try:
            cursor = conn.execute(
                """
                SELECT
                    s.MaSan,
                    s.TenSan,
                    l.MaLoaiSan,
                    l.TenLoaiSan,
                    l.GiaTheoGio
                FROM San s
                JOIN LoaiSan l ON s.MaLoaiSan = l.MaLoaiSan
                WHERE s.TenSan LIKE ?
                ORDER BY s.MaSan
                """,
                (f"%{keyword}%",),
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    # Lấy lịch đặt của 1 sân trong 1 ngày (bỏ qua phiếu đã hủy)
    # ngay: 'YYYY-MM-DD'
    def get_field_schedule(self, ma_san, ngay_su_dung):
        conn = connect_sqlite()
        try:
            cursor = conn.execute(
                """
                SELECT
                    p.MaPhieu,
                    k.TenKhach,
                    p.NgaySuDung,
                    p.ThoiGianBatDau,
                    p.ThoiGianKetThuc,
                    t.TenTrangThai
                FROM PhieuDatSan p
                JOIN KhachHang k ON p.MaKhach = k.MaKhach
                JOIN TrangThai t ON p.MaTrangThai = t.MaTrangThai
                WHERE p.MaSan = ?
                  AND p.NgaySuDung = ?
                  AND p.MaTrangThai <> ?
                ORDER BY p.ThoiGianBatDau
                """,
                (ma_san, ngay_su_dung, TRANG_THAI_HUY),
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    # Kiểm tra 1 sân còn trống trong khung giờ không
    # ngay: 'YYYY-MM-DD', gio: 'HH:MM:SS'
    def is_field_available(self, ma_san, ngay_su_dung, gio_bat_dau, gio_ket_thuc):
        if gio_ket_thuc <= gio_bat_dau:
            raise ValueError("Giờ kết thúc phải lớn hơn giờ bắt đầu")
        conn = connect_sqlite()
        try:
            # Trùng giờ khi: bắt đầu mới < kết thúc cũ VÀ kết thúc mới > bắt đầu cũ
            cursor = conn.execute(
                """
                SELECT COUNT(*) AS SoPhieuTrung
                FROM PhieuDatSan
                WHERE MaSan = ?
                  AND NgaySuDung = ?
                  AND MaTrangThai <> ?
                  AND ThoiGianBatDau < ?
                  AND ThoiGianKetThuc > ?
                """,
                (ma_san, ngay_su_dung, TRANG_THAI_HUY, gio_ket_thuc, gio_bat_dau),
            )
            return cursor.fetchone()["SoPhieuTrung"] == 0
        finally:
            conn.close()

    # Lấy các sân còn trống trong khung giờ (có thể lọc theo loại sân)
    def get_available_fields(
        self, ngay_su_dung, gio_bat_dau, gio_ket_thuc, ma_loai_san=None
    ):
        if gio_ket_thuc <= gio_bat_dau:
            raise ValueError("Giờ kết thúc phải lớn hơn giờ bắt đầu")

        conn = connect_sqlite()
        try:
            sql = """
                SELECT
                    s.MaSan,
                    s.TenSan,
                    l.MaLoaiSan,
                    l.TenLoaiSan,
                    l.GiaTheoGio
                FROM San s
                JOIN LoaiSan l ON s.MaLoaiSan = l.MaLoaiSan
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM PhieuDatSan p
                    WHERE p.MaSan = s.MaSan
                      AND p.NgaySuDung = ?
                      AND p.MaTrangThai <> ?
                      AND p.ThoiGianBatDau < ?
                      AND p.ThoiGianKetThuc > ?
                )
            """
            params = [ngay_su_dung, TRANG_THAI_HUY, gio_ket_thuc, gio_bat_dau]
            if ma_loai_san is not None:
                sql += " AND s.MaLoaiSan = ?"
                params.append(ma_loai_san)
            sql += " ORDER BY s.MaSan"
            cursor = conn.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
