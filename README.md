# Biometric Attendance Data Pipeline

An automated, end-to-end data pipeline designed to seamlessly synchronize attendance logs from physical ZKTeco/eSSL biometric hardware directly to a cloud PostgreSQL database, and subsequently to Google Sheets for reporting and analysis.

## 🚀 Overview

This project solves the manual effort required to extract attendance logs from biometric devices by fully automating the synchronization process. 

The core application (`attendance_sync.py`) connects directly to the biometric hardware over a local network, fetches new attendance logs using a sliding window, and pushes the data to a Neon PostgreSQL cloud database. Finally, a Google Apps Script (`fetch.gs`) pulls this data into Google Sheets for easy access by HR and management.

## 🏗️ Architecture Flow

1. **ZKTeco/eSSL Biometric Device**: Source of truth for employee punch-in/punch-out data.
2. **Python Sync Engine**: Runs as a background service (or executable) on a local network machine, polling the device every 10 minutes.
3. **Neon PostgreSQL Database**: Cloud data warehouse storing raw logs, daily aggregated attendance, and employee directories.
4. **Google Apps Script**: Periodically queries the database and populates a live Google Sheet.
5. **Google Sheets**: Final presentation layer for business users.

## 🛠️ Technologies Used

- **Language**: Python 3.x, JavaScript (Google Apps Script)
- **Database**: PostgreSQL (Neon Cloud)
- **Libraries**: `psycopg2` (DB interaction), `zk` (Biometric device communication)
- **Deployment**: Compiled as a standalone Windows Service using PyInstaller (`attendance_sync.exe`)

## 💡 Key Features

- **Smart State Recovery**: Maintains a `sync_state.json` file. If deleted or corrupted, the script automatically queries the PostgreSQL database for the latest timestamp to resume synchronization without missing or duplicating records.
- **Incremental Sync**: Only fetches new records from the device, reducing network load and database overhead.
- **Automated Aggregation**: Automatically calculates the first login and last logout of the day for each employee within the database itself using SQL `ON CONFLICT DO UPDATE`.
- **Sliding Window Refresh**: The Google Apps Script utilizes a 1-day sliding window to handle late logouts or delayed punches gracefully.

## 📂 Project Structure

- `attendance_sync.py`: Main Python script responsible for hardware connection and database synchronization.
- `fetch.gs`: Google Apps Script for pulling the latest data from Postgres to Google Sheets.
- `install_service.bat`: Script to install the application as a persistent Windows Service.
- Various utility scripts (`analyze_logs.py`, `check_ids.py`, etc.) used during the development and data validation phases.

## 🗄️ Database Schema

The pipeline automatically creates the following required tables in PostgreSQL upon its first run if they don't already exist:

```sql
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
```

## ⚙️ Setup & Configuration (For Developers)

### 1. Python Environment Setup
Install the required dependencies:
```bash
pip install psycopg2-binary zk
```

### 2. Database Configuration
You must provide your own PostgreSQL credentials. Create a `.env` file or update the placeholder values in the scripts:
- In `attendance_sync.py`: Replace `YOUR_DB_HOST`, `YOUR_DB_NAME`, `YOUR_DB_USER`, `YOUR_DB_PASSWORD`.
- In `fetch.gs`: Replace the JDBC connection string placeholders with your active credentials.

### 3. Hardware Configuration
Update the `DEVICE_IP` and `DEVICE_PORT` in `attendance_sync.py` to match your local biometric device.

### 4. Running the Sync
You can run the script manually:
```bash
python attendance_sync.py --once
```
Or use the provided batch files to install it as a Windows service for continuous background operation.

## 🔒 Security Note
Ensure that `.env` files, `sync_state.json`, and database credentials are never committed to version control. They have been intentionally removed and excluded via `.gitignore` in this repository.
