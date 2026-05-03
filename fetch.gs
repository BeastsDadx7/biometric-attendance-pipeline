/**
 * Fetches attendance data from the database using a sliding window.
 * Since there is no 'updated_at' column, it refreshes the last few days
 * to ensure late logouts are captured.
 */
function fetchCallsData() {
  const SCRIPT_PROP = PropertiesService.getScriptProperties();
  const LAST_SYNC_DATE_KEY = "LAST_SYNC_DATE";
  let lastSyncDateStr = SCRIPT_PROP.getProperty(LAST_SYNC_DATE_KEY);
  
  // Default to March 1st if never run
  if (!lastSyncDateStr) {
    lastSyncDateStr = '2026-03-01';
  }

  // To catch updates (like logouts) for the most recent day, 
  // we start the fetch from 1 day BEFORE the last sync point.
  const lastSyncDate = new Date(lastSyncDateStr);
  lastSyncDate.setDate(lastSyncDate.getDate() - 1); // Buffer for updates
  const fetchFromDate = Utilities.formatDate(lastSyncDate, "GMT+5:30", "yyyy-MM-dd");

  Logger.log("Refreshing data from: " + fetchFromDate + " onwards...");

  const conn = Jdbc.getConnection(
    "jdbc:postgresql://YOUR_DB_HOST:5432/YOUR_DB_NAME",
    "YOUR_DB_USER",
    "YOUR_DB_PASSWORD"
  );

  const stmt = conn.createStatement();
  const query = `
      SELECT DISTINCT 
          e.employee_name,
          da.*, 
          da.logout_time - da.login_time as total_hours  
      FROM daily_attendance da
      LEFT JOIN employees e
          ON e.employee_code = da.employee_id
      WHERE da.attendance_date >= '${fetchFromDate}'
      ORDER BY da.attendance_date ASC, e.employee_name ASC;
  `;

  const rs = stmt.executeQuery(query);
  const sheetName = "newdata";
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(sheetName);
  
  if (!sheet) {
    Logger.log("Creating missing sheet: '" + sheetName + "'");
    ss.insertSheet(sheetName);
    return fetchCallsData(); // Recursive call to retry now that sheet exists
  }

  const meta = rs.getMetaData();
  const columnCount = meta.getColumnCount();

  // If the sheet is empty, add headers
  if (sheet.getLastRow() === 0) {
    let headers = [];
    for (var i = 1; i <= columnCount; i++) {
      headers.push(meta.getColumnName(i));
    }
    sheet.getRange(1, 1, 1, columnCount).setValues([headers]);
  }

  // Fetch results into a Map to ensure we unique rows by (employee_id + date)
  let dataMap = new Map();
  let latestDateInDB = lastSyncDateStr;

  while (rs.next()) {
    let row = [];
    for (var col = 1; col <= columnCount; col++) {
      row.push(rs.getString(col));
    }
    
    // Create a unique key for this record: EmployeeID_Date
    const empId = rs.getString("employee_id");
    const attDate = rs.getString("attendance_date");
    const key = empId + "_" + attDate;
    dataMap.set(key, row);

    if (attDate > latestDateInDB) {
      latestDateInDB = attDate;
    }
  }

  if (dataMap.size > 0) {
    // 1. Get existing sheet data
    const lastRow = sheet.getLastRow();
    const existingData = lastRow > 1 ? sheet.getRange(2, 1, lastRow - 1, columnCount).getValues() : [];
    
    // 2. Update existing rows or prepare to append
    let finalDataMap = new Map();
    
    // Load existing items into final map
    existingData.forEach(row => {
      // Columns: 0:name, 1:emp_id, 2:date... (based on query)
      const key = row[1] + "_" + Utilities.formatDate(new Date(row[2]), "GMT", "yyyy-MM-dd");
      finalDataMap.set(key, row);
    });

    // Overwrite with fresh data from database
    dataMap.forEach((row, key) => {
      finalDataMap.set(key, row);
    });

    // 3. Sort by date and name for a clean sheet
    const sortedData = Array.from(finalDataMap.values()).sort((a, b) => {
      if (a[2] !== b[2]) return a[2] > b[2] ? 1 : -1;
      return a[0] > b[0] ? 1 : -1;
    });

    // 4. Write back to sheet
    sheet.getRange(2, 1, sortedData.length, columnCount).setValues(sortedData);
    
    // Update sync state
    SCRIPT_PROP.setProperty(LAST_SYNC_DATE_KEY, latestDateInDB);
    Logger.log("Update complete. Row count: " + sortedData.length + ". Latest date: " + latestDateInDB);
  } else {
    Logger.log("No records found from " + fetchFromDate);
  }

  rs.close();
  stmt.close();
  conn.close();
}

/**
 * Utility to clear sync memory and start fresh.
 */
function resetSync() {
  PropertiesService.getScriptProperties().deleteProperty("LAST_SYNC_DATE");
  Logger.log("Sync window reset to default.");
}