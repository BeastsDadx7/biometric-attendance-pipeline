import psycopg2

POSTGRES_HOST = "ep-delicate-hill-aderyqeu-pooler.c-2.us-east-1.aws.neon.tech"
POSTGRES_PORT = "5432"
POSTGRES_DB = "neondb"
POSTGRES_USER = "neondb_owner"
POSTGRES_PASSWORD = "npg_r8LV0GJsOxEm"

def check_counts():
    conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        database=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        sslmode="require"
    )
    with conn.cursor() as cur:
        print("--- Attendance Logs Count (Daily) ---")
        cur.execute("""
            SELECT DATE(log_date), count(*) 
            FROM attendance_logs 
            WHERE log_date >= '2026-02-01' 
            GROUP BY DATE(log_date) 
            ORDER BY DATE(log_date)
        """)
        for r in cur.fetchall():
            print(f"{r[0]}: {r[1]}")
            
        print("\n--- Daily Attendance Count (Daily) ---")
        cur.execute("""
            SELECT attendance_date, count(*) 
            FROM daily_attendance 
            WHERE attendance_date >= '2026-02-01' 
            GROUP BY attendance_date 
            ORDER BY attendance_date
        """)
        for r in cur.fetchall():
            print(f"{r[0]}: {r[1]}")
    conn.close()

if __name__ == "__main__":
    check_counts()
