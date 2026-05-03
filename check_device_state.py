from zk import ZK
import sys

def check_device():
    zk = ZK('192.168.1.205', port=4370, timeout=10)
    conn = None
    try:
        conn = zk.connect()
        print("Device Time: {0}".format(conn.get_time()))
        
        logs = conn.get_attendance()
        user_id = 'YT/GGN050'
        print("Logs for {0} today:".format(user_id))
        for l in logs:
            if str(l.user_id) == user_id and l.timestamp.date().year == 2026:
                print("  UID: {0} | Time: {1} | Punch: {2}".format(l.uid, l.timestamp, l.punch))
                
    except Exception as e:
        print("Error: {0}".format(str(e)))
    finally:
        if conn:
            conn.disconnect()

if __name__ == '__main__':
    check_device()
