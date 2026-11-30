from database import connect_sqlite


class Customer:
    # Lấy tất cả khách hàng
    def get_customers(self):
        conn = connect_sqlite()

        try:
            cursor = conn.execute("SELECT * FROM KhachHang")
            results = cursor.fetchall()

            return [dict(row) for row in results]

        finally:
            conn.close()

    # Tìm khách hàng theo tên
    def search_customer(self, name):
        conn = connect_sqlite()

        try:
            cursor = conn.execute(
                """
                SELECT MaKhach, TenKhach, SoDienThoai
                FROM KhachHang
                WHERE TenKhach LIKE ?
                """,
                (f"%{name}%",),
            )

            return [dict(row) for row in cursor.fetchall()]

        finally:
            conn.close()
