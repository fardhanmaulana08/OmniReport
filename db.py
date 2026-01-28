import mysql.connector
from mysql.connector import Error


def get_db_connection():
    try:
        # Konfigurasi database MySQL
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="omnireport",
            port=3308  # Sesuaikan port MySQL Anda
        )
        return connection
    except Error as e:
        print("\n" + "=" * 50)
        print("❌ GAGAL TERHUBUNG KE DATABASE!")
        print(f"Pesan Error: {e}")
        print("Pastikan MySQL sudah berjalan dan database 'omnireport' sudah dibuat")
        print("=" * 50 + "\n")
        return None


def execute_query(query, params=None, fetch=False):
    db = get_db_connection()
    if db is None:
        return [] if fetch else False

    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        if fetch:
            return cursor.fetchall()
        db.commit()
        return True
    except Error as e:
        print(f"❌ QUERY ERROR: {e}")
        return [] if fetch else False
    finally:
        cursor.close()
        db.close()
