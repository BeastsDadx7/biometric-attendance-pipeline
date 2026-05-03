from zk import ZK
import logging

DEVICE_IP = "192.168.1.205"
DEVICE_PORT = 4370
DEVICE_PASSWORD = 0

def inspect_logs():
    zk = ZK(DEVICE_IP, port=DEVICE_PORT, timeout=10, password=DEVICE_PASSWORD)
    conn = None
    try:
        conn = zk.connect()
        print(f"Connected to {DEVICE_IP}")
        attendance = conn.get_attendance()
        print(f"Total logs on machine: {len(attendance)}")
        
        # Sort logs by timestamp descending
        sorted_logs = sorted(attendance, key=lambda x: x.timestamp, reverse=True)
        
        print("\n--- Last 20 Logs on Machine ---")
        for log in sorted_logs[:20]:
            print(f"UID: {log.uid}, User: {log.user_id}, Time: {log.timestamp}, Punch: {log.punch}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn:
            conn.disconnect()

if __name__ == "__main__":
    inspect_logs()
