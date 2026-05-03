from zk import ZK
from datetime import datetime
from collections import Counter

DEVICE_IP = "192.168.1.205"
DEVICE_PORT = 4370
DEVICE_PASSWORD = 0

def analyze_distribution():
    zk = ZK(DEVICE_IP, port=DEVICE_PORT, timeout=10, password=DEVICE_PASSWORD)
    conn = None
    try:
        conn = zk.connect()
        print(f"Connected to {DEVICE_IP}")
        attendance = conn.get_attendance()
        print(f"Total logs on machine: {len(attendance)}")
        
        # Count logs per day for February 2026
        feb_logs = [log for log in attendance if log.timestamp.year == 2026 and log.timestamp.month == 2]
        print(f"Total February logs: {len(feb_logs)}")
        
        days_counter = Counter(log.timestamp.date() for log in feb_logs)
        
        print("\n--- February Log Distribution ---")
        for day in sorted(days_counter.keys()):
            print(f"{day}: {days_counter[day]} logs")
            
        print("\n--- Sample logs for Feb 10th ---")
        feb_10_logs = [log for log in feb_logs if log.timestamp.day == 10]
        for log in feb_10_logs[:5]:
            print(f"UID: {log.uid}, User: {log.user_id}, Time: {log.timestamp}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn:
            conn.disconnect()

if __name__ == "__main__":
    analyze_distribution()
