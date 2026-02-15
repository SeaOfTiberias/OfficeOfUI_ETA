"""
Database Configuration
Manages connections to both SQLite and SQL Server databases
"""

import os

# Database Type Selection
# Set to 'sqlite' or 'sqlserver'
DATABASE_TYPE = 'sqlserver'  # Changed from 'sqlite' to 'sqlserver'

# SQLite Configuration
SQLITE_CONFIG = {
    'database': r'database\ui_tax_performance.db'
}

# SQL Server Configuration
SQLSERVER_CONFIG = {
    'server': 'SPN-SQL01',
    'database': 'UI_PBI_ADDITIONAL_TEXT',
    'driver': '{SQL Server}',  # Native driver for better performance
    'trusted_connection': 'yes'  # Windows Authentication
}

def get_connection_string():
    """Get the appropriate connection string based on DATABASE_TYPE"""
    if DATABASE_TYPE == 'sqlserver':
        return (
            f"DRIVER={SQLSERVER_CONFIG['driver']};"
            f"SERVER={SQLSERVER_CONFIG['server']};"
            f"DATABASE={SQLSERVER_CONFIG['database']};"
            f"Trusted_Connection={SQLSERVER_CONFIG['trusted_connection']};"
        )
    else:
        return SQLITE_CONFIG['database']

def get_connection():
    """Get a database connection based on DATABASE_TYPE"""
    if DATABASE_TYPE == 'sqlserver':
        import pyodbc
        conn_string = get_connection_string()
        return pyodbc.connect(conn_string)
    else:
        import sqlite3
        return sqlite3.connect(SQLITE_CONFIG['database'])

def get_database_info():
    """Return information about the current database configuration"""
    if DATABASE_TYPE == 'sqlserver':
        return {
            'type': 'SQL Server',
            'server': SQLSERVER_CONFIG['server'],
            'database': SQLSERVER_CONFIG['database'],
            'connection_string': get_connection_string()
        }
    else:
        return {
            'type': 'SQLite',
            'database': SQLITE_CONFIG['database']
        }

# SQL dialect differences
def get_current_timestamp_sql():
    """Get the SQL for current timestamp based on database type"""
    if DATABASE_TYPE == 'sqlserver':
        return 'GETDATE()'
    else:
        return 'CURRENT_TIMESTAMP'

def get_limit_clause(limit):
    """Get the LIMIT clause based on database type"""
    if DATABASE_TYPE == 'sqlserver':
        return f'TOP {limit}'
    else:
        return f'LIMIT {limit}'

def get_autoincrement_sql():
    """Get the auto-increment syntax based on database type"""
    if DATABASE_TYPE == 'sqlserver':
        return 'IDENTITY(1,1)'
    else:
        return 'AUTOINCREMENT'
