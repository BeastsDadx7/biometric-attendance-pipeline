from zk import ZK
import io

def dump_all_logs():
    zk = ZK('192.168.1.205', port=4370, timeout=10)
    conn = None
    try:
        conn = zk.connect()
        print("Connected to device")
        logs = conn.get_attendance()
        # Sort by timestamp descending
        sorted_logs = sorted(logs, key=lambda x: x.timestamp, reverse=True)
        
        with io.open('full_hardware_dump.txt', 'w', encoding='utf-8') as f:
            f.write(u"Total logs: {0}\n".format(len(logs)))
            f.write(u"--- Latest 200 logs ---\n")
            for l in sorted_logs[:200]:
                line = u"UID: {0} | User: {1} | Time: {2} | Punch: {3}\n".format(l.uid, l.user_id, l.timestamp, l.punch)
                f.write(line)
        print("Dumped latest logs to full_hardware_dump.txt")
    except Exception as e:
        print("Error: {0}".format(str(e)))
    finally:
        if conn:
            conn.disconnect()

if __name__ == '__main__':
    dump_all_logs()
