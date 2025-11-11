import mysql.connector
from mysql.connector import Error, pooling
from config import Config

# Create connection pool for better performance
connection_pool = None

def init_connection_pool():
    """Initialize database connection pool"""
    global connection_pool
    try:
        connection_pool = pooling.MySQLConnectionPool(
            pool_name="gamesxplore_pool",
            pool_size=5,
            pool_reset_session=True,
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        print("✓ Database connection pool created successfully")
        return True
    except Error as e:
        print(f"✗ Error creating connection pool: {e}")
        return False

def get_db_connection():
    """
    Get database connection from pool or create new connection
    Returns: MySQL connection object or None
    """
    global connection_pool
    
    try:
        # Try to get connection from pool
        if connection_pool:
            connection = connection_pool.get_connection()
            return connection
        
        # Fallback: create direct connection
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            autocommit=False
        )
        return connection
    
    except Error as e:
        print(f"✗ Error connecting to MySQL: {e}")
        return None

def close_db_connection(connection):
    """
    Close database connection
    Args: connection - MySQL connection object
    """
    try:
        if connection and connection.is_connected():
            connection.close()
            print("✓ Database connection closed")
    except Error as e:
        print(f"✗ Error closing connection: {e}")

def test_db_connection():
    """
    Test database connection
    Returns: (success: bool, message: str)
    """
    try:
        connection = get_db_connection()
        if not connection:
            return False, "Failed to establish connection"
        
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if result:
            return True, "Database connection successful"
        return False, "Query execution failed"
    
    except Error as e:
        return False, f"Database error: {str(e)}"

def execute_query(query, params=None, fetch=False, fetch_one=False):
    """
    Execute a database query with error handling
    Args:
        query - SQL query string
        params - Query parameters (tuple)
        fetch - Whether to fetch results (SELECT queries)
        fetch_one - Fetch only one result
    Returns: (success: bool, result: any, message: str)
    """
    connection = None
    try:
        connection = get_db_connection()
        if not connection:
            return False, None, "Database connection failed"
        
        cursor = connection.cursor(dictionary=True)
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        if fetch:
            if fetch_one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()
            cursor.close()
            return True, result, "Query executed successfully"
        else:
            connection.commit()
            affected_rows = cursor.rowcount
            last_id = cursor.lastrowid
            cursor.close()
            return True, {'affected_rows': affected_rows, 'last_id': last_id}, "Query executed successfully"
    
    except Error as e:
        if connection:
            connection.rollback()
        return False, None, f"Database error: {str(e)}"
    
    finally:
        if connection:
            close_db_connection(connection)

def check_table_exists(table_name):
    """
    Check if a table exists in the database
    Returns: bool
    """
    try:
        connection = get_db_connection()
        if not connection:
            return False
        
        cursor = connection.cursor()
        cursor.execute(f"""
            SELECT COUNT(*)
            FROM information_schema.tables 
            WHERE table_schema = '{Config.DB_NAME}' 
            AND table_name = '{table_name}'
        """)
        result = cursor.fetchone()
        cursor.close()
        connection.close()
        
        return result[0] > 0
    
    except Error as e:
        print(f"Error checking table: {e}")
        return False
