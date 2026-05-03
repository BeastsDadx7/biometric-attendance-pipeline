from zk import ZK
import psycopg2
from datetime import datetime

POSTGRES_HOST = "ep-delicate-hill-aderyqeu-pooler.c-2.us-east-1.aws.neon.tech"
POSTGRES_PORT = "5432"
POSTGRES_DB = "neondb"
POSTGRES_USER = "neondb_owner"
POSTGRES_PASSWORD = "npg_r8LV0GJsOxEm"

DEVICE_IP = "192.168.1.205"

def compare_logs():
    # 1. Get DB logs for today
    conn = psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        database=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        sslmode="require"
    )
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, log_date FROM attendance_logs WHERE DATE(log_date) = '2026-02-10'")
    db_logs = {(str(user_id), log_date.replace(tzinfo=None)) for user_id, log_date in cursor.fetchall()}
    conn.close()
    
    # 2. Get Device logs
    zk = ZK(DEVICE_IP, port=4370, timeout=10)
    dev_conn = zk.connect()
    attendance = dev_conn.get_attendance()
    dev_conn.disconnect()
    
    # Filter for today only
    today_hw = [l for l in attendance if l.timestamp.date() == datetime(2026, 2, 10).date()]
    
    print(f"Hardware logs today: {len(today_hw)}")
    print(f"DB logs today: {len(db_logs)}")
    
    missing = []
    for l in today_hw:
        if (str(l.user_id), l.timestamp) not in db_logs:
            missing.append(l)
            
    if not missing:
        print("All hardware logs for today are present in the DB!")
    else:
        print(f"Missing {len(missing)} logs in DB:")
        # Sort by timestamp
        missing.sort(key=lambda x: x.timestamp)
        for l in missing:
            print(f"  UID: {l.uid} | User: {l.user_id} | Time: {l.timestamp}")

if __name__ == "__main__":
    compare_logs()
