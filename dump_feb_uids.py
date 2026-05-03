from zk import ZK
from datetime import datetime

DEVICE_IP = "192.168.1.205"
DEVICE_PORT = 4370
DEVICE_PASSWORD = 0

def dump_feb_uids():
    zk = ZK(DEVICE_IP, port=DEVICE_PORT, timeout=10, password=DEVICE_PASSWORD)
    conn = None
    try:
        conn = zk.connect()
        attendance = conn.get_attendance()
        
        feb_logs = [log for log in attendance if log.timestamp.year == 2026 and log.timestamp.month == 2]
        
        print("UID,Timestamp,User")
        for log in sorted(feb_logs, key=lambda x: x.timestamp):
            print(f"{log.uid},{log.timestamp},{log.user_id}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn:
            conn.disconnect()

if __name__ == "__main__":
    dump_feb_uids()
