"""
SQL Server Connection Test and Database Setup
Tests connection to SQL Server and creates database if needed
"""

import pyodbc
import sys

SQL_SERVER = 'SPN-SQL01'
SQL_DATABASE = 'UI_PBI_ADDITIONAL_TEXT'

def test_server_connection():
    """Test connection to SQL Server (without specifying database)"""
    print("="*80)
    print("Testing SQL Server Connection")
    print("="*80)
    
    # Try connecting to master database first (using native driver for better performance)
    conn_string = f'DRIVER={{SQL Server}};SERVER={SQL_SERVER};DATABASE=master;Trusted_Connection=yes;'
    
    try:
        conn = pyodbc.connect(conn_string)
        print(f"[OK] Connected to SQL Server: {SQL_SERVER}")
        return conn
    except Exception as e:
        print(f"[ERROR] Cannot connect to SQL Server: {e}")
        print("\nPossible issues:")
        print("1. SQL Server name might be incorrect")
        print("2. SQL Server is not running")
        print("3. Windows Authentication is not enabled")
        print("4. Firewall is blocking connection")
        sys.exit(1)

def check_database_exists(conn):
    """Check if the target database exists"""
    cursor = conn.cursor()
    
    print(f"\nChecking if database '{SQL_DATABASE}' exists...")
    
    query = f"""
    SELECT database_id, name, create_date 
    FROM sys.databases 
    WHERE name = '{SQL_DATABASE}'
    """
    
    cursor.execute(query)
    result = cursor.fetchone()
    
    if result:
        print(f"[OK] Database '{SQL_DATABASE}' exists")
        print(f"     Created: {result.create_date}")
        return True
    else:
        print(f"[WARN] Database '{SQL_DATABASE}' does NOT exist")
        return False

def list_available_databases(conn):
    """List all databases on the server"""
    cursor = conn.cursor()
    
    print("\nAvailable databases on server:")
    print("-" * 80)
    
    query = "SELECT name FROM sys.databases ORDER BY name"
    cursor.execute(query)
    
    databases = cursor.fetchall()
    for db in databases:
        print(f"  - {db.name}")
    
    return [db.name for db in databases]

def create_database(conn):
    """Create the target database"""
    cursor = conn.cursor()
    
    print(f"\nAttempting to create database '{SQL_DATABASE}'...")
    
    try:
        # Create database
        cursor.execute(f"CREATE DATABASE [{SQL_DATABASE}]")
        conn.commit()
        print(f"[OK] Database '{SQL_DATABASE}' created successfully")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to create database: {e}")
        print("\nYou may not have CREATE DATABASE permissions.")
        print("Please contact your database administrator to:")
        print(f"1. Create database '{SQL_DATABASE}'")
        print(f"2. Grant you access to the database")
        return False

def check_permissions(conn):
    """Check user permissions"""
    cursor = conn.cursor()
    
    print("\nChecking your permissions...")
    print("-" * 80)
    
    # Get current user
    cursor.execute("SELECT SYSTEM_USER, USER_NAME()")
    user_info = cursor.fetchone()
    print(f"Connected as: {user_info[0]}")
    
    # Check server roles
    cursor.execute("""
        SELECT r.name 
        FROM sys.server_principals u
        JOIN sys.server_role_members m ON u.principal_id = m.member_principal_id
        JOIN sys.server_principals r ON m.role_principal_id = r.principal_id
        WHERE u.name = SYSTEM_USER
    """)
    
    roles = cursor.fetchall()
    if roles:
        print("\nServer roles:")
        for role in roles:
            print(f"  - {role.name}")
    else:
        print("\nNo server roles assigned")

def test_database_connection():
    """Test connection to the specific database"""
    print(f"\nTesting connection to database '{SQL_DATABASE}'...")
    
    conn_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};Trusted_Connection=yes;'
    
    try:
        conn = pyodbc.connect(conn_string)
        print(f"[OK] Successfully connected to {SQL_SERVER}/{SQL_DATABASE}")
        
        # Test permissions
        cursor = conn.cursor()
        cursor.execute("SELECT HAS_PERMS_BY_NAME(DB_NAME(), 'DATABASE', 'CREATE TABLE')")
        can_create_tables = cursor.fetchone()[0]
        
        if can_create_tables:
            print("[OK] You have CREATE TABLE permissions")
        else:
            print("[WARN] You do NOT have CREATE TABLE permissions")
            print("       You will need db_ddladmin role or CREATE TABLE permission")
        
        conn.close()
        return True
    except Exception as e:
        print(f"[ERROR] Cannot connect to database: {e}")
        return False

def main():
    """Main diagnostic process"""
    print("="*80)
    print("SQL Server Database Setup and Diagnostics")
    print("="*80)
    print(f"Server: {SQL_SERVER}")
    print(f"Database: {SQL_DATABASE}")
    print("="*80)
    
    # Step 1: Test server connection
    conn = test_server_connection()
    
    # Step 2: Check permissions
    check_permissions(conn)
    
    # Step 3: List available databases
    available_dbs = list_available_databases(conn)
    
    # Step 4: Check if target database exists
    db_exists = check_database_exists(conn)
    
    # Step 5: Create database if it doesn't exist
    if not db_exists:
        print("\n" + "="*80)
        response = input(f"Would you like to create database '{SQL_DATABASE}'? (yes/no): ")
        
        if response.lower() in ['yes', 'y']:
            if create_database(conn):
                db_exists = True
        else:
            print("\nDatabase creation skipped.")
            print("Please ask your DBA to create the database or use an existing one.")
            
            # Suggest similar database names
            similar = [db for db in available_dbs if 'PBI' in db.upper() or 'UI' in db.upper()]
            if similar:
                print("\nSimilar databases found:")
                for db in similar:
                    print(f"  - {db}")
    
    # Step 6: Test connection to target database
    if db_exists:
        print("\n" + "="*80)
        test_database_connection()
    
    # Close connection
    conn.close()
    
    # Summary
    print("\n" + "="*80)
    print("Summary")
    print("="*80)
    
    if db_exists:
        print(f"[OK] Database '{SQL_DATABASE}' is ready")
        print("\nYou can now run the migration script:")
        print("  python migrate_to_sqlserver.py")
    else:
        print(f"[ACTION REQUIRED] Database '{SQL_DATABASE}' needs to be created")
        print("\nOptions:")
        print("1. Ask your DBA to create the database")
        print("2. Use an existing database (update SQL_DATABASE in migrate_to_sqlserver.py)")
        print("3. Get CREATE DATABASE permissions and run this script again")

if __name__ == "__main__":
    main()
