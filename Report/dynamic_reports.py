from django.http import JsonResponse
from django.conf import settings
from django.db import connections
import copy
import logging
import pytz
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# ==================== DB & Table Utilities ====================

def get_all_db_names():
    with connections['default'].cursor() as cursor:
        cursor.execute("""
            SELECT name 
            FROM sys.databases
            WHERE name NOT IN ('master', 'tempdb', 'model', 'msdb', 'Plant');
        """)
        db_names = [row[0] for row in cursor.fetchall()]
        # Ensure PWGS is always included in the list
        if 'PWGS' not in db_names:
            db_names.append('PWGS')
        return db_names

def get_dynamic_connection(db_name):
    if db_name in connections.databases:
        return connections[db_name]
    db_config = copy.deepcopy(settings.DATABASES['default'])
    db_config['NAME'] = db_name
    connections.databases[db_name] = db_config
    return connections[db_name]

def get_all_tables(db_name):
    # For PWGS, return predefined tables
    if db_name.lower() == 'pwgs':
        return ['logdata', 'logdata1', 'alarmserver', 'auditlog']
    conn = get_dynamic_connection(db_name)
    with conn.cursor() as cursor:
        cursor.execute("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES;")
        return [row[0].lower() for row in cursor.fetchall()]

def db_has_batch_header(db_name):
    # PWGS does not have batch_header, so always return False for it
    if db_name.lower() == 'pwgs':
        return False
    conn = get_dynamic_connection(db_name)
    tables = get_all_tables(db_name)
    for table in tables:
        with conn.cursor() as cursor:
            cursor.execute(f"""
                SELECT COLUMN_NAME
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_NAME = %s;
            """, [table])
            columns = [col[0].lower() for col in cursor.fetchall()]
            if "batch_header" in columns:
                logger.debug(f"Found batch_header in {db_name}.{table}")
                return True
    return False

# ==================== Fetch Table Data ====================

def fetch_by_date(db_name, table_name, from_date=None, to_date=None, batch_name=None):
    conn = get_dynamic_connection(db_name)
    date_column = None
    batch_column = "batch_header" if batch_name else None

    # Detect date column with more options
    with conn.cursor() as cursor:
        cursor.execute(f"""
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = %s;
        """, [table_name])
        columns = [col[0] for col in cursor.fetchall()]
        logger.debug(f"Columns for {db_name}.{table_name}: {columns}")
        for col in columns:
            if not batch_name and ("date" in col.lower() or "time" in col.lower() or "date_time" in col.lower()):
                date_column = col
                logger.debug(f"Detected date column: {date_column}")
                break

    # Convert from_date and to_date to IST and adjust for full day
    ist = pytz.timezone('Asia/Kolkata')
    from_datetime = None
    to_datetime = None
    if from_date and to_date:
        from_datetime = ist.localize(datetime.strptime(f"{from_date} 00:00:00", "%Y-%m-%d %H:%M:%S"))
        to_datetime = ist.localize(datetime.strptime(f"{to_date} 23:59:59", "%Y-%m-%d %H:%M:%S"))
        # Convert to UTC for database query (assuming database uses UTC)
        from_utc = from_datetime.astimezone(pytz.utc)
        to_utc = to_datetime.astimezone(pytz.utc)
        logger.debug(f"Converted IST range to UTC: {from_utc} to {to_utc}")

    # If no date column and filtering by date, return all rows without filtering
    if (not date_column and from_date and to_date) or (batch_name and not batch_column):
        logger.debug(f"No {'date' if not batch_name else 'batch_header'} column found for {db_name}.{table_name}")
        query = f"SELECT * FROM {table_name}"
        params = []
    elif batch_name and batch_column:
        query = f"SELECT * FROM {table_name} WHERE {batch_column} = %s"
        params = [batch_name]
    else:
        query = f"""
            SELECT * FROM {table_name}
            WHERE {date_column} >= %s AND {date_column} <= %s
        """ if from_date and to_date and date_column else f"SELECT * FROM {table_name}"
        params = [from_utc, to_utc] if from_date and to_date and date_column else []

    with conn.cursor() as cursor:
        try:
            cursor.execute(query, params)
            rows = cursor.fetchall()
            col_names = [desc[0] for desc in cursor.description] if cursor.description else columns
            logger.debug(f"Fetched {len(rows)} rows for {db_name}.{table_name} with query: {query} and params: {params}")
            return {"columns": col_names, "rows": rows}
        except Exception as e:
            logger.error(f"Error fetching data for {db_name}.{table_name}: {str(e)}")
            return {"columns": columns, "rows": []}

# ==================== Case 1 Logic ====================

def get_case1_report(db_name, from_date=None, to_date=None, batch_name=None):
    tables = get_all_tables(db_name)
    report_data = {}
    for table in tables:
        if db_name.lower() == 'pwgs':
            if table.lower() in ["logdata", "logdata1", "alarmserver", "auditlog"]:
                data = fetch_by_date(db_name, table, from_date, to_date, batch_name)
                report_data[table] = data
                logger.debug(f"Processed {db_name}.{table}: {len(data['rows'])} rows")
        else:
            if table.lower().startswith("report") or table.lower() in ["alarmserver", "auditlog"]:
                data = fetch_by_date(db_name, table, from_date, to_date, batch_name)
                report_data[table] = data
                logger.debug(f"Processed {db_name}.{table}: {len(data['rows'])} rows")
    return report_data

# ==================== Main Filter Logic ====================

def get_filtered_report(db_name, from_date=None, to_date=None, batch_name=None):
    if db_has_batch_header(db_name):
        if batch_name:
            return {
                "mode": "batch_header",
                "data": get_case1_report(db_name, None, None, batch_name)
            }
        else:
            logger.debug(f"Skipping date filtering for {db_name} due to batch_header")
            return {"mode": "batch_header", "data": {}}
    else:
        return {
            "mode": "date_range",
            "data": get_case1_report(db_name, from_date, to_date)
        }

# ==================== Combined Function ====================

def fetch_combined_report_data(db_name, table_name, from_date=None, to_date=None, batch_name=None):
    combined = {}
    table_name = table_name.lower()
    tables = get_all_tables(db_name)
    if table_name in tables:
        if db_name.lower() == 'pwgs' or table_name.lower().startswith("report") or table_name in ["alarmserver", "auditlog"]:
            combined[table_name] = fetch_by_date(db_name, table_name, from_date, to_date, batch_name)

    if "alarmserver" in tables:
        combined["alarmserver"] = fetch_by_date(db_name, "alarmserver", from_date, to_date, batch_name)
    if "auditlog" in tables:
        combined["auditlog"] = fetch_by_date(db_name, "auditlog", from_date, to_date, batch_name)
    # if "alarmlog" in tables:
    #     combined["alarmlog"] = fetch_by_date(db_name, "alarmlog", from_date, to_date, batch_name)

    logger.debug(f"Returning combined data for {db_name}.{table_name}: {combined.keys()}")
    return combined