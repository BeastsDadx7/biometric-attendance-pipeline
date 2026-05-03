from zk import ZK
import io
import sys

def get_logs():
    zk = ZK('192.168.1.205', port=4370, timeout=10)
    conn = None
    try:
        conn = zk.connect()
        logs = conn.get_attendance()
        # Sort by timestamp descending
        sorted_logs = sorted(logs, key=lambda x: x.timestamp, reverse=True)
        
        with io.open('hardware_logs_final.txt', 'w', encoding='utf-8') as f:
            f.write(u'--- Latest Logs on Device ---\n')
            for l in sorted_logs[:10]:
                line = u'UID: {0} | User: {1} | Time: {2} | Punch: {3}\n'.format(l.uid, l.user_id, l.timestamp, l.punch)
                f.write(line)
        print("Successfully wrote latest logs to hardware_logs_final.txt")
    except Exception as e:
        print("Error: {0}".format(str(e)))
        sys.exit(1)
    finally:
        if conn:
            conn.disconnect()

if __name__ == '__main__':
    get_logs()
