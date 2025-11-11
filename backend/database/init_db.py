import mysql.connector
from mysql.connector import Error
import sys
import os

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Connect without specifying database
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create database
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
            print(f"✓ Database '{Config.DB_NAME}' created or already exists")
            
            cursor.close()
            connection.close()
            return True
    
    except Error as e:
        print(f"✗ Error creating database: {e}")
        return False

def execute_sql_file(filepath):
    """Execute SQL commands from a file"""
    try:
        # Read SQL file
        with open(filepath, 'r') as file:
            sql_script = file.read()
        
        # Connect to database
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Split and execute SQL statements
            statements = sql_script.split(';')
            
            for statement in statements:
                statement = statement.strip()
                if statement:
                    try:
                        cursor.execute(statement)
                        print(f"✓ Executed: {statement[:50]}...")
                    except Error as e:
                        print(f"✗ Error executing statement: {e}")
                        print(f"  Statement: {statement[:100]}...")
            
            connection.commit()
            cursor.close()
            connection.close()
            
            print("✓ SQL file executed successfully")
            return True
    
    except FileNotFoundError:
        print(f"✗ SQL file not found: {filepath}")
        return False
    except Error as e:
        print(f"✗ Database error: {e}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def verify_tables():
    """Verify that all tables were created"""
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Get all tables
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            print("\n✓ Tables in database:")
            for table in tables:
                print(f"  - {table[0]}")
            
            cursor.close()
            connection.close()
            return True
    
    except Error as e:
        print(f"✗ Error verifying tables: {e}")
        return False

def initialize_database():
    """Main function to initialize the database"""
    print("=" * 50)
    print("GamesXplore Database Initialization")
    print("=" * 50)
    
    # Step 1: Create database
    print("\nStep 1: Creating database...")
    if not create_database():
        print("✗ Failed to create database. Exiting.")
        return False
    
    # Step 2: Execute schema file
    print("\nStep 2: Creating tables and inserting data...")
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    if not execute_sql_file(schema_path):
        print("✗ Failed to execute schema. Exiting.")
        return False
    
    # Step 3: Verify tables
    print("\nStep 3: Verifying tables...")
    if not verify_tables():
        print("✗ Failed to verify tables.")
        return False
    
    print("\n" + "=" * 50)
    print("✓ Database initialization completed successfully!")
    print("=" * 50)
    return True

if __name__ == "__main__":
    # Run initialization
    success = initialize_database()
    
    if success:
        print("\nYou can now run your Flask application!")
        sys.exit(0)
    else:
        print("\n✗ Database initialization failed!")
        sys.exit(1)