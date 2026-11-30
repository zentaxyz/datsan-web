from database import connect_sqlite


class Booking:
    # Lấy tất cả phiếu đặt sân
    def get_bookings(self):
        conn = connect_sqlite()

        try:
            cursor = conn.execute(
                """
                SELECT
                    p.MaPhieu,
                    k.TenKhach,
                    s.TenSan,
                    p.NgaySuDung,
                    p.ThoiGianBatDau,
                    p.ThoiGianKetThuc,
                    p.TongTien,
                    t.TenTrangThai
                FROM PhieuDatSan p
                JOIN KhachHang k ON p.MaKhach = k.MaKhach
                JOIN San s ON p.MaSan = s.MaSan
                JOIN TrangThai t ON p.MaTrangThai = t.MaTrangThai
                """
            )

            return [dict(row) for row in cursor.fetchall()]

        finally:
            conn.close()
