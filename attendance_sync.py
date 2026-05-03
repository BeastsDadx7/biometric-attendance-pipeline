"""
eSSL Attendance Data Sync to PostgreSQL (Direct Hardware Version)
Syncs attendance logs directly from ZKTeco/eSSL hardware to PostgreSQL.
Supports running as a Windows Service.
"""

import os
import json
import time
import logging
import sys
from datetime import datetime
from pathlib import Path
import ctypes

import psycopg2
from psycopg2.extras import execute_values
from zk import ZK, const

# Hardcoded PostgreSQL Credentials (Replace with your own credentials)
POSTGRES_HOST = "YOUR_DB_HOST"
POSTGRES_PORT = "5432"
POSTGRES_DB = "YOUR_DB_NAME"
POSTGRES_USER = "YOUR_DB_USER"
POSTGRES_PASSWORD = "YOUR_DB_PASSWORD"

# Hardware Configuration
DEVICE_IP = "192.168.1.205"
DEVICE_PORT = 4370
DEVICE_PASSWORD = 0

# File paths and Persistence Logic
def get_base_dir():
    """Get the correct directory for storage."""
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).parent
    return Path(__file__).parent

BASE_DIR = get_base_dir()
SYNC_STATE_FILE = BASE_DIR / "sync_state.json"
LOG_FILE = BASE_DIR / "attendance_sync.log"

SYNC_INTERVAL_MINUTES = 10
WORK_HOURS_START = 8   # 8 AM
WORK_HOURS_END = 21    # 9 PM

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def hide_console():
    """Hide the console window."""
    try:
        kernel32 = ctypes.WinDLL('kernel32')
        user32 = ctypes.WinDLL('user32')
        hWnd = kernel32.GetConsoleWindow()
        if hWnd:
            user32.ShowWindow(hWnd, 0)
            style = user32.GetWindowLongW(hWnd, -20)
            user32.SetWindowLongW(hWnd, -20, style | 0x00000080)
    except Exception as e:
        logger.error(f"Failed to hide console: {e}")

def connect_postgres():
    """Connect to PostgreSQL database."""
    return psycopg2.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        database=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        sslmode="require"
    )

def ensure_tables(pg_conn):
    """Ensure necessary tables exist."""
    with pg_conn.cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_attendance (
                employee_id TEXT,
                attendance_date DATE,
                login_time TIMESTAMP,
                logout_time TIMESTAMP,
                UNIQUE(employee_id, attendance_date)
            );
            CREATE TABLE IF NOT EXISTS attendance_logs (
                device_log_id TEXT,
                user_id TEXT,
                log_date TIMESTAMP,
                direction INTEGER,
                device_id TEXT,
                source_table TEXT,
                synced_at TIMESTAMP,
                UNIQUE(device_log_id, source_table)
            );
            CREATE TABLE IF NOT EXISTS employees (
                employee_id TEXT PRIMARY KEY,
                employee_code TEXT,
                employee_name TEXT,
                synced_at TIMESTAMP
            );
        """)
    pg_conn.commit()

def load_sync_state():
    """Load sync state."""
    if SYNC_STATE_FILE.exists():
        try:
            with open(SYNC_STATE_FILE, "r") as f:
                state = json.load(f)
                # Convert string timestamp back to datetime if exists
                if state.get('last_timestamp') and isinstance(state['last_timestamp'], str):
                    try:
                        state['last_timestamp'] = datetime.fromisoformat(state['last_timestamp'])
                    except:
                        pass
                return state
        except:
            pass
    return {"last_timestamp": None}

def save_sync_state(state):
    """Save sync state."""
    state_to_save = state.copy()
    if state_to_save.get('last_timestamp') and isinstance(state_to_save['last_timestamp'], datetime):
        state_to_save['last_timestamp'] = state_to_save['last_timestamp'].isoformat()
    
    with open(SYNC_STATE_FILE, "w") as f:
        json.dump(state_to_save, f, indent=2, default=str)

def get_last_timestamp_from_db(pg_conn):
    """Attempt to recover last_timestamp from PostgreSQL logs."""
    logger.info("Sync state missing. Attempting to recover last timestamp from database...")
    try:
        with pg_conn.cursor() as cursor:
            cursor.execute("SELECT MAX(log_date) FROM attendance_logs")
            res = cursor.fetchone()
            if res and res[0]:
                logger.info(f"Recovered last timestamp from DB: {res[0]}")
                return res[0]
        
        logger.info("Database is empty or no logs found for recovery.")
        return None
    except Exception as e:
        logger.error(f"Failed to recover state from DB: {e}")
        return None

def update_daily_attendance(pg_conn, user_date_map):
    """Update daily_attendance for specific users/dates."""
    if not user_date_map:
        return
    logger.info(f"Updating daily attendance for {len(user_date_map)} entries...")
    with pg_conn.cursor() as cursor:
        for user_id, date_obj in user_date_map:
            cursor.execute("""
                INSERT INTO daily_attendance (employee_id, attendance_date, login_time, logout_time)
                SELECT 
                    user_id, 
                    DATE(log_date), 
                    MIN(CASE WHEN log_date::time < '14:00:00' THEN log_date ELSE NULL END), 
                    MAX(CASE WHEN log_date::time >= '14:00:00' THEN log_date ELSE NULL END)
                FROM attendance_logs
                WHERE user_id = %s AND DATE(log_date) = %s
                GROUP BY user_id, DATE(log_date)
                ON CONFLICT (employee_id, attendance_date) 
                DO UPDATE SET 
                    login_time = EXCLUDED.login_time,
                    logout_time = EXCLUDED.logout_time;
            """, (user_id, date_obj))
    pg_conn.commit()

def sync_from_hardware():
    """Main sync function pulling from hardware."""
    logger.info("=" * 50)
    logger.info("Starting hardware sync cycle...")
    state = load_sync_state()
    pg_conn = None
    zk = None
    
    try:
        pg_conn = connect_postgres()
        ensure_tables(pg_conn)
        
        zk = ZK(DEVICE_IP, port=DEVICE_PORT, timeout=10, password=DEVICE_PASSWORD)
        conn = zk.connect()
        logger.info(f"Connected to device at {DEVICE_IP}")
        
        conn.disable_device()
        try:
            # Sync Employees
            logger.info("Syncing users from device...")
            users = conn.get_users()
            if users:
                with pg_conn.cursor() as pg_cursor:
                    upsert_query = """
                        INSERT INTO employees (employee_id, employee_code, employee_name, synced_at)
                        VALUES %s
                        ON CONFLICT (employee_id) DO UPDATE SET
                            employee_code = EXCLUDED.employee_code,
                            employee_name = EXCLUDED.employee_name,
                            synced_at = EXCLUDED.synced_at
                    """
                    values = [(str(u.user_id), u.user_id, u.name, datetime.now()) for u in users]
                    execute_values(pg_cursor, upsert_query, values)
                pg_conn.commit()
                logger.info(f"Synced {len(users)} users")

            # Sync Attendance Logs
            attendance = conn.get_attendance()
            
            # State Recovery if needed
            if state.get('last_timestamp') is None:
                last_ts = get_last_timestamp_from_db(pg_conn)
                if last_ts is None:
                    # Initial setup: Use current max device timestamp to avoid historical sync
                    if attendance:
                        last_ts = max(log.timestamp for log in attendance)
                        logger.info(f"First-time sync: initializing to current device max timestamp: {last_ts}")
                    else:
                        last_ts = datetime.now()
                state['last_timestamp'] = last_ts
                save_sync_state(state)

            last_timestamp = state['last_timestamp']
            # Ensure last_timestamp is timezone-naive for comparison if machine logs are naive
            if isinstance(last_timestamp, datetime) and last_timestamp.tzinfo:
                last_timestamp = last_timestamp.replace(tzinfo=None)

            logger.info(f"Fetching logs since Time > {last_timestamp}")
            new_logs = [log for log in attendance if log.timestamp > last_timestamp]
            
            if new_logs:
                affected_user_dates = set()
                with pg_conn.cursor() as pg_cursor:
                    insert_query = """
                        INSERT INTO attendance_logs (device_log_id, user_id, log_date, direction, device_id, source_table, synced_at)
                        VALUES %s
                        ON CONFLICT DO NOTHING
                    """
                    values = []
                    for log in new_logs:
                        # Ensure unique_id is consistent by ignoring timezone info
                        ts_str = log.timestamp.replace(tzinfo=None).isoformat()
                        unique_id = f"{log.user_id}|{ts_str}"
                        values.append((unique_id, str(log.user_id), log.timestamp, log.punch, DEVICE_IP, "HARDWARE", datetime.now()))
                        affected_user_dates.add((str(log.user_id), log.timestamp.date()))
                    
                    execute_values(pg_cursor, insert_query, values)
                pg_conn.commit()
                
                # Update state to the latest log timestamp
                state['last_timestamp'] = max(log.timestamp for log in new_logs)
                logger.info(f"Synced {len(new_logs)} new logs")
                
                update_daily_attendance(pg_conn, affected_user_dates)
            else:
                logger.info("No new logs found.")

        finally:
            conn.enable_device()
            conn.disconnect()
            
        state["last_sync_run"] = datetime.now().isoformat()
        save_sync_state(state)
        return True

    except Exception as e:
        logger.error(f"Sync failed: {e}")
        return False
    finally:
        if pg_conn:
            pg_conn.close()

def is_work_hours():
    current_hour = datetime.now().hour
    return WORK_HOURS_START <= current_hour < WORK_HOURS_END

def main():
    logger.info("Hardware Sync Service Started")
    while True:
        if is_work_hours():
            sync_from_hardware()
            time.sleep(SYNC_INTERVAL_MINUTES * 60)
        else:
            time.sleep(60)

if __name__ == "__main__":
    hide_console()
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        sync_from_hardware()
    else:
        main()
