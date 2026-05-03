-- PostgreSQL Database Schema for Biometric Attendance Pipeline

-- Tracks aggregated daily attendance (first login, last logout)
CREATE TABLE IF NOT EXISTS daily_attendance (
    employee_id TEXT,
    attendance_date DATE,
    login_time TIMESTAMP,
    logout_time TIMESTAMP,
    UNIQUE(employee_id, attendance_date)
);

-- Stores raw punch logs directly from the biometric device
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

-- Employee directory synchronized from the device
CREATE TABLE IF NOT EXISTS employees (
    employee_id TEXT PRIMARY KEY,
    employee_code TEXT,
    employee_name TEXT,
    synced_at TIMESTAMP
);
