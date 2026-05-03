import psycopg2

POSTGRES_HOST = "ep-delicate-hill-aderyqeu-pooler.c-2.us-east-1.aws.neon.tech"
POSTGRES_PORT = "5432"
POSTGRES_DB = "neondb"
POSTGRES_USER = "neondb_owner"
POSTGRES_PASSWORD = "npg_r8LV0GJsOxEm"

def check_ids():
    conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        database=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        sslmode="require"
    )
    with conn.cursor() as cur:
        print("--- Sample IDs from attendance_logs ---")
        cur.execute("""
            SELECT device_log_id, user_id, log_date, source_table 
            FROM attendance_logs 
            ORDER BY synced_at DESC 
            LIMIT 20
        """)
        for r in cur.fetchall():
            print(f"ID: {r[0]} | User: {r[1]} | Date: {r[2]} | Source: {r[3]}")
    conn.close()

if __name__ == "__main__":
    check_ids()
