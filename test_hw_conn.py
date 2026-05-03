from zk import ZK, const

def test_connection(ip, port=4370, timeout=5, password=0):
    zk = ZK(ip, port=port, timeout=timeout, password=password)
    conn = None
    try:
        print(f"Connecting to {ip}:{port}...")
        conn = zk.connect()
        print("Connected successfully!")
        
        print("Disabling device...")
        conn.disable_device()
        
        print("Fetching firmare version...")
        print(f"Firmware: {conn.get_firmware_version()}")
        
        print("Fetching serial number...")
        print(f"Serial: {conn.get_serialnumber()}")
        
        print("Fetching attendance logs...")
        attendance = conn.get_attendance()
        print(f"Total logs on device: {len(attendance)}")
        
        print("Enabling device...")
        conn.enable_device()
        
    except Exception as e:
        print(f"Process failed: {e}")
    finally:
        if conn:
            conn.disconnect()
            print("Disconnected.")

if __name__ == "__main__":
    test_connection("192.168.1.205", password=0)
